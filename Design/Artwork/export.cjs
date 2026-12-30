// Export the two share images separately from the mechanical build.
const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('@resvg/resvg-js');
for (const name of ['cover', 'header']) {
  const template = fs.readFileSync(path.join(__dirname, name + '.svg'), 'utf8');
  const svg = template.replace(/xlink:href="(.*?)"/g, (_, file) => {
    const bytes = fs.readFileSync(path.resolve(__dirname, file));
    const format = file.endsWith('.svg') ? 'svg+xml' : 'png';
    return 'xlink:href="data:image/' + format + ';base64,' + bytes.toString('base64') + '"';
  });
  const image = new Resvg(svg, {font: {defaultFontFamily: 'Helvetica Neue'}}).render();
  const bytes = image.asPng();
  if (name === 'cover' && bytes.length >= 1000000) throw Error('Preview exceeds 1 MB');
  fs.writeFileSync(path.join(__dirname, '../../docs/brand/', name + '.png'), bytes);
}
