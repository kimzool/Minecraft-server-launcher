// Mojang 버전 JSON 의 rules(운영체제·기능 조건) 해석
import os from 'node:os';

export interface Rule {
  action: 'allow' | 'disallow';
  os?: { name?: string; arch?: string; version?: string };
  features?: Record<string, boolean>;
}

export function mojangOsName(): 'windows' | 'osx' | 'linux' {
  return process.platform === 'win32' ? 'windows' : process.platform === 'darwin' ? 'osx' : 'linux';
}

export function mojangArch(): string {
  return process.arch === 'x64' ? 'x86_64' : process.arch === 'ia32' ? 'x86' : process.arch;
}

export function rulesAllow(rules: Rule[] | undefined, features: Record<string, boolean> = {}): boolean {
  if (!rules || rules.length === 0) return true;
  let allowed = false;
  for (const r of rules) {
    let match = true;
    if (r.os) {
      if (r.os.name && r.os.name !== mojangOsName()) match = false;
      if (r.os.arch && r.os.arch !== mojangArch() && !(r.os.arch === 'x86' && process.arch === 'ia32')) match = false;
      if (r.os.version && !new RegExp(r.os.version).test(os.release())) match = false;
    }
    if (r.features) {
      for (const [k, v] of Object.entries(r.features)) if ((features[k] ?? false) !== v) match = false;
    }
    if (match) allowed = r.action === 'allow';
  }
  return allowed;
}

/** "group:artifact:version[:classifier]" → maven 경로 */
export function mavenPath(name: string, ext = 'jar'): string {
  const [group, artifact, version, classifier] = name.split(':');
  const file = `${artifact}-${version}${classifier ? '-' + classifier : ''}.${ext}`;
  return `${group.replace(/\./g, '/')}/${artifact}/${version}/${file}`;
}
