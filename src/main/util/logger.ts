// 런처 로그 (launcher/logs/launcher.log). 모든 줄은 redact() 로 토큰·이메일을 가린 뒤 기록합니다.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { redact, redactHome } from './logsafe';

let logFile = '';
const MAX = 2 * 1024 * 1024;

export function initLogger(dir: string) {
  fs.mkdirSync(dir, { recursive: true });
  logFile = path.join(dir, 'launcher.log');
  try { if (fs.statSync(logFile).size > MAX) fs.renameSync(logFile, logFile + '.old'); } catch { /* 없음 */ }
}

export function log(level: 'INFO' | 'WARN' | 'ERROR', msg: string) {
  const line = `${new Date().toISOString()} [${level}] ${redactHome(redact(msg), os.homedir())}\n`;
  if (logFile) fs.appendFileSync(logFile, line);
  if (level !== 'INFO') process.stderr.write(line);
}

export function tailLog(lines = 200): string {
  try {
    const text = fs.readFileSync(logFile, 'utf8');
    return redact(text.split('\n').slice(-lines).join('\n'));
  } catch { return '(아직 로그가 없어요)'; }
}

export function logPath() { return logFile; }
