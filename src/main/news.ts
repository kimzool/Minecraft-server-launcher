// 공지·여행 소식 — GitHub 에 올린 news.json 을 읽습니다.
// (관리자는 tools/post-news.mjs 로 디스코드와 news.json 에 동시에 올립니다)
import fs from 'node:fs/promises';
import path from 'node:path';
import { Paths } from './config';
import { fetchJson } from './install/download';

export type NewsTag = '공지' | '새 지방' | '이벤트' | '업데이트';
export interface NewsItem { id: string; date: string; tag: NewsTag; title: string; body: string; pinned?: boolean; link?: string }
export interface NewsFile { schema: 1; items: NewsItem[] }

const TAGS: NewsTag[] = ['공지', '새 지방', '이벤트', '업데이트'];

function clean(raw: any): NewsItem[] {
  if (!raw || !Array.isArray(raw.items)) return [];
  return raw.items.slice(0, 100).map((i: any) => ({
    id: String(i.id ?? ''),
    date: String(i.date ?? '').slice(0, 10),
    tag: TAGS.includes(i.tag) ? i.tag : '공지',
    title: String(i.title ?? '').slice(0, 120),
    body: String(i.body ?? '').slice(0, 4000),
    pinned: !!i.pinned,
    // 링크는 https 만 (화면에서 외부 브라우저로 엶)
    link: typeof i.link === 'string' && i.link.startsWith('https://') ? i.link : undefined,
  })).filter((i: NewsItem) => i.title);
}

/** 받아 오고, 실패하면 마지막으로 받은 것을 보여 줌 */
export async function loadNews(paths: Paths, url: string, fallbackFile?: string): Promise<{ items: NewsItem[]; offline: boolean }> {
  const cache = path.join(paths.launcherData, 'news-cache.json');
  try {
    if (!url) throw new Error('no url');
    const raw = await fetchJson(url);
    const items = clean(raw);
    await fs.mkdir(paths.launcherData, { recursive: true });
    await fs.writeFile(cache, JSON.stringify({ schema: 1, items }));
    return { items, offline: false };
  } catch {
    for (const f of [cache, fallbackFile].filter(Boolean) as string[]) {
      try { return { items: clean(JSON.parse(await fs.readFile(f, 'utf8'))), offline: !!url }; } catch { /* 다음 */ }
    }
    return { items: [], offline: true };
  }
}
