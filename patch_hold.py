import pathlib

p = pathlib.Path('index.html')
s = p.read_text()

old = """  const a = laneAdvice(dets, W, H);
  let stepLine = '';
  if (a.best === 'hold') stepLine = ' All lanes crowded. Stop and re-check.';
  else if (a.best !== 'center') stepLine = ' Take the ' + a.best + ' step.';
  else stepLine = ' Centre line is clear, step straight on.';
  return { ...base, text: base.text + terrainLine + stepLine, short: (base.short || base.text) + stepLine, lane: a.best };"""

new = """  const a = laneAdvice(dets, W, H);
  if (a.best === 'hold') {
    // the generic "step around it" advice contradicts a full stop, so drop it
    const stopText = 'Obstacles across the trail ahead. All lanes crowded, stop and re-check.' + terrainLine;
    return { ...base, text: stopText, short: 'All lanes crowded. Stop.', lane: 'hold', level: 'warn' };
  }
  const stepLine = a.best === 'center'
    ? ' Centre line is clear, step straight on.'
    : ' Take the ' + a.best + ' step.';
  return { ...base, text: base.text + terrainLine + stepLine, short: (base.short || base.text) + stepLine, lane: a.best };"""

assert old in s
s = s.replace(old, new, 1)
p.write_text(s)
print('hold narration fixed:', s.count('All lanes crowded, stop and re-check.'))
