import { astro } from 'iztro';

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i > 0 ? process.argv[i + 1] : def;
}
const date = arg('date', '');
const time = arg('time', '12:00');
const gender = arg('gender', '男');
const type = arg('type', 'solar');
const asJson = process.argv.includes('--json');
function timeIndex(t) {
  const [h] = t.split(':').map(Number);
  if (h === 23) return 12;          // 晚子时
  if (h === 0) return 0;            // 早子时
  return Math.floor((h + 1) / 2);  // 丑=1 ... 亥=11
}
const ti = timeIndex(time);
const a = type === 'lunar'
  ? astro.byLunar(date, ti, gender, false, 'zh-CN')
  : astro.bySolar(date, ti, gender, true, 'zh-CN');
const j = a.toJSON();
if (asJson) { console.log(JSON.stringify(j, null, 2)); process.exit(0); }

const s = (x) => (x ? String(x) : '');
const stars = (arr) => arr.map((k) =>
  k.name + (k.brightness ? `(${k.brightness})` : '') + (k.mutagen ? `[${k.mutagen}]` : '')
).join(' ') || '—';
console.log('紫微斗数命盘  ' + j.solarDate + '  ' + time + '  ' + j.gender + '  ' + j.lunarDate);
console.log('四柱 ' + j.chineseDate + '　五行局 ' + j.fiveElementsClass + '　命主 ' + j.soul + '　身主 ' + j.body
  + '　命宫 ' + j.earthlyBranchOfSoulPalace + '　身宫 ' + j.earthlyBranchOfBodyPalace);
console.log('-'.repeat(72));
for (const p of j.palaces) {
  const head = (p.name + (p.isBodyPalace ? '·身' : '')).padEnd(8, '　');
  console.log(`${head}${p.heavenlyStem}${p.earthlyBranch}  主:${stars(p.majorStars)}`);
  console.log(`        辅:${stars(p.minorStars)}`);
  console.log(`        杂:${p.adjectiveStars.map(x => x.name).join(' ') || '—'}  大限${p.decadal.range[0]}-${p.decadal.range[1]}`);
}

const byBranch = (b) => j.palaces.find((p) => p.earthlyBranch === b);
const soulPalace = j.palaces.find((p) => p.name === '命宫');
const tri = ['命宫', '财帛', '官禄', '迁移'].map((n) => j.palaces.find((p) => p.name === n)).filter(Boolean);
console.log('');
console.log('【三方四正】');
for (const p of tri) console.log(` ${p.name}(${p.heavenlyStem}${p.earthlyBranch}) ${stars(p.majorStars)}`);
