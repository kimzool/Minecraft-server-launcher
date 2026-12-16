// 로그·오류 보고서에 토큰이나 개인정보가 찍히지 않게 가리는 도구.
// 모든 로그 출력은 반드시 redact() 를 거칩니다.

const PATTERNS: [RegExp, string][] = [
  // JWT (Minecraft/Xbox 토큰) — 점 3개로 이어진 base64url
  [/eyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}/g, '<토큰 가림>'],
  // Microsoft 액세스·새로고침 토큰 (EwA..., M.C5..., 0.A... 형태의 긴 문자열)
  [/\b(?:Ew[A-Za-z0-9+/=_-]{40,}|M\.[A-Z0-9]{2,4}_[A-Za-z0-9!*$._-]{40,})/g, '<토큰 가림>'],
  // 실행 인자의 --accessToken 값
  [/(--accessToken\s+)(?!<)\S+/g, '$1<토큰 가림>'],
  // key=value / "key": "value" 형태
  [/((?:access_token|refresh_token|accessToken|refreshToken|identityToken|id_token|code|code_verifier)["']?\s*[:=]\s*["']?)(?!<)[^"'\s&,}]+/gi, '$1<가림>'],
  // Authorization 헤더
  [/(Authorization:\s*(?:Bearer|XBL3\.0)\s+)(?!<)\S+/gi, '$1<가림>'],
  // 이메일 주소
  [/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '<이메일 가림>'],
];

export function redact(text: string): string {
  let out = text;
  for (const [re, rep] of PATTERNS) out = out.replace(re, rep);
  return out;
}

/** 사용자 이름이 들어간 경로를 ~ 로 줄여서 보고서에 붙일 때 씁니다. */
export function redactHome(text: string, home: string): string {
  if (!home) return text;
  return text.split(home).join('~');
}

export type LogFn = (msg: string) => void;
export const safeLog: LogFn = msg => console.log(redact(msg));
