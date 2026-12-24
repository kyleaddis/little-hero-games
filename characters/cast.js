const hop = (g, t, a) => { g.position.y = a === 'happy' ? Math.abs(Math.sin(t * 6)) * .15 : 0; };
const critter = (k, label, old) => [k, { label, size: 1, gap: 2.6, h: k === 'long' || k === 'bunny' ? 2.3 : 1.9, old: () => old(k), make: () => makeRig(k, 'std', MODELS[k].pal), oldAnim: hop }];
const pteroPal = v => { const p = dinoPal(v); p[1] = 0xffc93a; return p; };
const CAST = {
  dino: { label: 'Dino', size: 1, gap: 4, h: 3.2, old: () => makeDino(DINO_VARIANTS[0]), make: () => makeRig('dino', 'v0', dinoPal(DINO_VARIANTS[0])), oldAnim: (g, t, a) => animDino(g, t, a === 'chomp' || a === 'hit' ? 'munch' : a === 'happy' ? 'happy' : 'hungry', 1) },
  dinos: { label: 'Dino colours', size: 1, gap: 2.9, h: 3.2, variants: DINO_VARIANTS.map((v, i) => () => makeRig('dino', 'v' + i, dinoPal(v))) },
  ...Object.fromEntries([critter('dog', 'Dog', makePet), critter('cat', 'Cat', makePet), critter('bunny', 'Bunny', makePet), critter('rex', 'Baby rex', makeBaby), critter('trike', 'Baby trike', makeBaby), critter('long', 'Baby long-neck', makeBaby), critter('zib', 'Zib', makeAlien), critter('pip', 'Pip', makeAlien), critter('bloo', 'Bloo', makeAlien)]),
  crew: { label: 'Everyone', size: 1, gap: 1.75, h: 2.6, variants: ['dog', 'cat', 'bunny', 'rex', 'trike', 'long', 'zib', 'pip', 'bloo'].map(k => () => makeRig(k, 'std', MODELS[k].pal)) },
};
