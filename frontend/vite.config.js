import {defineConfig} from 'vite'
import {existsSync} from 'node:fs'
import {resolve} from 'node:path'
import tailwind from 'tailwindcss'

const mock=existsSync('../contracts/mock_project.json')?'../contracts/mock_project.json':'./mock_project.json'
export default defineConfig({
 resolve:{alias:{'../contracts/mock_project.json':resolve(mock)}},
 server:{fs:{allow:[process.cwd(),resolve('../contracts')]},proxy:{
 '/api':'http://localhost:8000','/static':'http://localhost:8000'
 }},
 css:{postcss:{plugins:[tailwind({content:['./*.tsx','./index.html'],corePlugins:{preflight:false}})]}}
})
