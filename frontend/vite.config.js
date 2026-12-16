import path from 'node:path'
const shared = process.env.SCOUT_MODULES
export default {
  server: {proxy: {'/api': process.env.VITE_API || 'http://127.0.0.1:8000'}},
  resolve: {alias: shared ? Object.fromEntries(['react-dom','react','lucide-react'].map(name=>[name,path.resolve(shared,name)])) : {}},
  esbuild: {jsx:'automatic'}
}
