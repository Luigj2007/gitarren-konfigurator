<script>
  import { T } from '@threlte/core'
  import { OPTIONS } from './config.js'

  let { model, config } = $props()

  // three.js ändert Namen: Leerzeichen -> _, Punkte/Doppelpunkte werden entfernt
  const clean = (n) => n.replace(/\s/g, '_').replace(/[\[\]\.:\/]/g, '')
  const STAND = ['Bar', 'Joint', 'Legs', 'Pading', 'Pading.001', 'Pading.002'].map(clean)
  const find = (group, id) => OPTIONS[group].items.find((i) => i.id === id)

  const top = new Set()
  const fret = new Set()
  const hardware = new Set()
  const standNodes = new Set()
  const morphMeshes = []
  let bodyMat = null
  let neckMat = null

  const root = model.getObjectByName(clean('Acoustic Guitar Cutaway')) ?? model

  model.traverse((o) => {
    if (!o.isMesh) return
    o.castShadow = true
    if (o.morphTargetInfluences?.length) {
      o.frustumCulled = false
      morphMeshes.push(o)
    }

    // Node direkt unter der Wurzel (bei zwei Materialien ist das eine Gruppe)
    let node = o
    while (node.parent && node.parent !== root && node.parent !== model) node = node.parent
    const name = clean(node.name)
    if (STAND.includes(name)) standNodes.add(node)

    const mat = o.material
    if (mat.name === 'Sounboard') top.add(mat)
    if (mat.name === 'Brass polished') hardware.add(mat)
    if (mat.name === 'Fretboard') {
      mat.userData.map0 = mat.map
      fret.add(mat)
    }
    // "Glossy Black" wird von mehreren Teilen geteilt -> für Zargen und Hals eigene Kopie
    if (mat.name === 'Glossy Black') {
      if (name === 'Backboard' || name === 'Sideboards') {
        bodyMat ??= mat.clone()
        o.material = bodyMat
      } else if (name === 'Neck') {
        neckMat ??= mat.clone()
        o.material = neckMat
      }
    }
  })

  $effect(() => {
    const c = find('top', config.top).color
    top.forEach((m) => m.color.set(c))
  })

  $effect(() => {
    bodyMat?.color.set(find('body', config.body).color)
  })

  $effect(() => {
    neckMat?.color.set(find('neck', config.neck).color)
  })

  $effect(() => {
    const item = find('fret', config.fret)
    fret.forEach((m) => {
      m.map = item.map ? m.userData.map0 : null
      m.color.set(item.color)
      m.needsUpdate = true
    })
  })

  $effect(() => {
    const c = find('hardware', config.hardware).color
    hardware.forEach((m) => m.color.set(c))
  })

  $effect(() => {
    standNodes.forEach((n) => (n.visible = config.stand))
  })

  // Morph Targets über den Namen aus Blender ("Breite", "Tiefe")
  $effect(() => {
    for (const m of morphMeshes) {
      const dict = m.morphTargetDictionary
      if (!dict) continue
      m.morphTargetInfluences[dict.Breite] = config.width
      m.morphTargetInfluences[dict.Tiefe] = config.depth
    }
  })
</script>

<T is={model} />
