// Export the share images and logos separately from the mechanical build.
const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('@resvg/resvg-js');
for (const name of ['cover', 'header']) {
  const template = fs.readFileSync(path.join(__dirname, name + '.svg'), 'utf8');
  const svg = template.replace(/xlink:href="(.*?)"/g, function embed(_, file) {
    const bytes = fs.readFileSync(path.resolve(__dirname, file));
    const format = file.endsWith('.svg') ? 'svg+xml' : 'png';

    return 'xlink:href="data:image/' + format + ';base64,' + bytes.toString('base64') + '"';
  });
  const image = new Resvg(svg, { font: { defaultFontFamily: 'Helvetica Neue' } }).render();
  const bytes = image.asPng();
  if (name === 'cover' && bytes.length >= 1000000) throw Error('Preview exceeds 1 MB');
  fs.writeFileSync(path.join(__dirname, '../../docs/brand/', name + '.png'), bytes);
}

// Keep each combined logo independent of external images and fonts.
const folder = path.resolve(__dirname, '../../docs/brand');
function drawing(file) {
  const svg = fs.readFileSync(path.join(folder, file + '.svg'), 'utf8');
  const content = svg.slice(svg.indexOf('</title>') + 8, svg.lastIndexOf('</svg>')).trim();
  const fill = svg.match(/<svg [^>]*fill="([^"]+)"/);

  return fill ? '<g fill="' + fill[1] + '">' + content + '</g>' : content;
}
for (const mono of [false, true]) {
  const base = mono ? 'logo-ink' : 'logo';
  const mark = drawing(mono ? 'split' : 'signal');
  const lettering = drawing(mono ? 'wordmark-ink' : 'wordmark');
  const svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 196" role="img">',
    '<title>Loom Service</title>',
    '<g transform="translate(0 14) scale(1.5)">',
    mark,
    '</g>',
    '<g transform="translate(230 0)">',
    lettering,
    '</g>',
    '</svg>',
    ''
  ].join('\n');
  fs.writeFileSync(path.join(folder, base + '.svg'), svg);
  const png = new Resvg(svg, { fitTo: { mode: 'width', value: 2160 } }).render().asPng();
  fs.writeFileSync(path.join(folder, base + '.png'), png);
}
