// Lets plain TypeScript (e.g. the VS Code default) understand .vue imports.
declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<object, object, unknown>
  export default component
}