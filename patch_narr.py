import pathlib

p = pathlib.Path('index.html')
s = p.read_text()

old = """  const extra = (Math.abs(g) >= 9) ? ' ' + terrain.charAt(0).toUpperCase() + terrain.slice(1) + '.' : ' ' + terrain.charAt(0).toUpperCase() + terrain.slice(1) + '.';
  return { ...base, text: base.text + extra, short: (base.short || base.text) + extra };"""

new = """  const terrainLine = ' ' + terrain.charAt(0).toUpperCase() + terrain.slice(1) + '.';
  const a = laneAdvice(dets, W, H);
  let stepLine = '';
  if (a.best === 'hold') stepLine = ' All lanes crowded. Stop and re-check.';
  else if (a.best !== 'center') stepLine = ' Take the ' + a.best + ' step.';
  else stepLine = ' Centre line is clear, step straight on.';
  return { ...base, text: base.text + terrainLine + stepLine, short: (base.short || base.text) + stepLine, lane: a.best };"""

assert old in s
s = s.replace(old, new, 1)
p.write_text(s)
print('narration lane line:', s.count("Take the ' + a.best + ' step."))
