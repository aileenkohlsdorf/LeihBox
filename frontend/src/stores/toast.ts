import { reactive } from 'vue'

export interface Toast {
  id: number
  text: string
  kind: 'success' | 'error'
}

export const toasts = reactive<Toast[]>([])
let id = 0

export function toast(text: string, kind: Toast['kind'] = 'success') {
  const t = { id: ++id, text, kind }
  toasts.push(t)
  setTimeout(() => {
    const i = toasts.findIndex((x) => x.id === t.id)
    if (i >= 0) toasts.splice(i, 1)
  }, 3500)
}

/** Returns a readable error message from a catch block. */
export const errorText = (e: unknown) =>
  e instanceof Error ? e.message : 'Es ist ein Fehler aufgetreten.'
