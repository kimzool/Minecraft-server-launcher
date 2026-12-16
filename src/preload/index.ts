// 화면(renderer) ↔ 메인 사이의 안전한 통로.
// 화면 쪽은 Node.js 를 직접 쓸 수 없고, 여기 열어 둔 함수만 쓸 수 있습니다.
import { contextBridge, ipcRenderer, IpcRendererEvent } from 'electron';

const api = {
  getInfo: () => ipcRenderer.invoke('app:info'),
  getSettings: () => ipcRenderer.invoke('settings:get'),
  saveSettings: (s: unknown) => ipcRenderer.invoke('settings:save', s),
  getServerStatus: () => ipcRenderer.invoke('server:status'),
  getNews: () => ipcRenderer.invoke('news:get'),
  getOptionalGroups: () => ipcRenderer.invoke('pack:groups'),
  startJourney: () => ipcRenderer.invoke('journey:start'),
  cancelJourney: () => ipcRenderer.invoke('journey:cancel'),
  repair: () => ipcRenderer.invoke('fix:repair'),
  clearCache: () => ipcRenderer.invoke('fix:clear-cache'),
  readLog: () => ipcRenderer.invoke('fix:log'),
  copyReport: () => ipcRenderer.invoke('fix:report'),
  openGameFolder: () => ipcRenderer.invoke('open:game-folder'),
  openExternal: (url: string) => ipcRenderer.invoke('open:external', url),
  listAccounts: () => ipcRenderer.invoke('accounts:list'),
  login: (mode: 'browser' | 'device') => ipcRenderer.invoke('accounts:login', mode),
  copyText: (text: string) => ipcRenderer.invoke('clipboard:write', text),
  cancelLogin: () => ipcRenderer.invoke('accounts:cancel-login'),
  switchAccount: (uuid: string) => ipcRenderer.invoke('accounts:switch', uuid),
  logout: (uuid: string) => ipcRenderer.invoke('accounts:logout', uuid),
  on: (channel: 'auth:device-code' | 'game:exited' | 'game:crashed', cb: (p: unknown) => void) => {
    if (!['auth:device-code', 'game:exited', 'game:crashed'].includes(channel)) return () => {};
    const h = (_e: IpcRendererEvent, p: unknown) => cb(p);
    ipcRenderer.on(channel, h);
    return () => ipcRenderer.removeListener(channel, h);
  },
  onProgress: (cb: (p: unknown) => void) => {
    const h = (_e: IpcRendererEvent, p: unknown) => cb(p);
    ipcRenderer.on('journey:progress', h);
    return () => ipcRenderer.removeListener('journey:progress', h);
  },
};

contextBridge.exposeInMainWorld('kimzool', api);
export type KimzoolApi = typeof api;
