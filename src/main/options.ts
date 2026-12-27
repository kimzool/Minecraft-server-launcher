// [새 파일] 게임 설정(options.txt)의 단축키를 한 번만 맞춰 둡니다.
// - 셰이더 새로고침(Iris)의 기본 키 R 이 코블몬의 포켓몬 내보내기 R 과 겹쳐서 F9 로 옮깁니다.
// - 플레이어마다 한 번만 바꿉니다. 그 뒤에 플레이어가 게임 안에서 다시 바꾼 키는 건드리지 않습니다.
import fs from 'node:fs/promises';
import path from 'node:path';

const MIGRATIONS: { id: string; key: string; from: string[]; to: string }[] = [
  { id: 'iris-reload-f9', key: 'key_iris.keybind.reload', from: ['key.keyboard.r'], to: 'key.keyboard.f9' },
];

export async function ensureKeybinds(gameDir: string): Promise<string[]> {
  const stateFile = path.join(gameDir, '.cbv-keybinds.json');
  let done: string[] = [];
  try { done = JSON.parse(await fs.readFile(stateFile, 'utf8')).done ?? []; } catch { /* 처음 */ }
  const todo = MIGRATIONS.filter(m => !done.includes(m.id));
  if (!todo.length) return [];

  const file = path.join(gameDir, 'options.txt');
  let text = '';
  try { text = await fs.readFile(file, 'utf8'); }
  catch (e) { if ((e as NodeJS.ErrnoException).code !== 'ENOENT') throw e; }
  const eol = text.includes('\r\n') ? '\r\n' : '\n';
  const lines = text ? text.split(/\r?\n/) : [];
  if (lines.length && lines[lines.length - 1] === '') lines.pop();

  const changed: string[] = [];
  for (const m of todo) {
    const i = lines.findIndex(l => l.startsWith(m.key + ':'));
    // 줄이 없으면 게임 기본값(R)이 쓰이므로 새로 넣음. 플레이어가 이미 다른 키로 바꿨으면 그대로 둠
    if (i < 0) { lines.push(`${m.key}:${m.to}`); changed.push(m.id); }
    else if (m.from.includes(lines[i].slice(m.key.length + 1).trim())) { lines[i] = `${m.key}:${m.to}`; changed.push(m.id); }
  }
  await fs.mkdir(gameDir, { recursive: true });
  if (changed.length) {
    const tmp = file + '.tmp';
    await fs.writeFile(tmp, lines.join(eol) + eol, 'utf8');
    await fs.rename(tmp, file);
  }
  await fs.writeFile(stateFile, JSON.stringify({ done: [...done, ...todo.map(m => m.id)] }));
  return changed;
}
