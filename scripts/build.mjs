import { build } from 'esbuild';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
const [shell, license] = await Promise.all(['src/shell.html', 'THIRD_PARTY_LICENSE.txt'].map(p => readFile(p, 'utf8')));
const out = await build({ entryPoints:['src/game.js'], bundle:true, minify:true, write:false, format:'iife', target:'es2020', loader:{'.glb':'binary'}, legalComments:'none' });
const script = out.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
await mkdir('dist', {recursive:true});
await writeFile('dist/index.html', shell.replace('<!--GAME-->', () => `<!-- Three.js engine license:\n${license}\n-->\n<script>${script}</script>`));
console.log('Ready: dist/index.html');
