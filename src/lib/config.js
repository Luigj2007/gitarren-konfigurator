// Optionen des Konfigurators. Farben als Hex-Werte.

export const OPTIONS = {
  top: {
    label: 'Decke',
    items: [
      { id: 'natur', label: 'Natur', color: '#ffffff', swatch: '#e6c48f' },
      { id: 'honig', label: 'Honig', color: '#f0a55a', swatch: '#c98a45' },
      { id: 'rot', label: 'Rot', color: '#d4552f', swatch: '#a63a1c' },
      { id: 'schwarz', label: 'Schwarz', color: '#2b2b2b', swatch: '#1a1a1a' }
    ]
  },
  body: {
    label: 'Zargen',
    items: [
      { id: 'schwarz', label: 'Schwarz', color: '#0a0a0a', swatch: '#0a0a0a' },
      { id: 'blau', label: 'Blau', color: '#0c3c75', swatch: '#0c3c75' },
      { id: 'rot', label: 'Rot', color: '#5e0f20', swatch: '#5e0f20' },
      { id: 'gruen', label: 'Grün', color: '#10402c', swatch: '#10402c' },
      { id: 'weiss', label: 'Weiß', color: '#e9e5da', swatch: '#e9e5da' }
    ]
  },
  neck: {
    label: 'Hals',
    items: [
      { id: 'ahorn', label: 'Ahorn', color: '#c9965a', swatch: '#c9965a' },
      { id: 'mahagoni', label: 'Mahagoni', color: '#5a2a16', swatch: '#5a2a16' }
    ]
  },
  fret: {
    label: 'Griffbrett',
    items: [
      { id: 'palisander', label: 'Palisander', color: '#ffffff', map: true, swatch: '#4a2c20' },
      { id: 'ebenholz', label: 'Ebenholz', color: '#3a3a3a', map: true, swatch: '#16110f' },
      { id: 'ahorn', label: 'Ahorn', color: '#dcb985', map: false, swatch: '#dcb985' }
    ]
  },
  hardware: {
    label: 'Hardware',
    items: [
      { id: 'gold', label: 'Gold', color: '#f4a64f', swatch: '#e0a44c' },
      { id: 'chrom', label: 'Chrom', color: '#dde1e6', swatch: '#cfd3d8' },
      { id: 'schwarz', label: 'Schwarz', color: '#232326', swatch: '#232326' }
    ]
  }
}

export const DEFAULT_CONFIG = {
  top: 'natur',
  body: 'schwarz',
  neck: 'ahorn',
  fret: 'palisander',
  hardware: 'gold',
  stand: true,
  width: 0, // Morph Target "Breite"
  depth: 0, // Morph Target "Tiefe"
  dark: false
}

// Kamera-Positionen (Meter, Boden bei y = 0)
export const VIEWS = {
  gesamt: { label: 'Gesamt', pos: [1.05, 0.8, 2.25], target: [0, 0.55, 0] },
  korpus: { label: 'Korpus', pos: [0.55, 0.52, 0.95], target: [0, 0.36, 0.02] },
  kopf: { label: 'Kopfplatte', pos: [0.32, 1.06, 0.62], target: [0, 1.0, -0.09] },
  seite: { label: 'Seite', pos: [2.1, 0.62, 0.15], target: [0, 0.55, -0.01] },
  rueck: { label: 'Rückseite', pos: [-1.0, 0.75, -2.1], target: [0, 0.55, -0.03] }
}
