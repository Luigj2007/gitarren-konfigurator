<script>
  import { T, useTask, useThrelte } from '@threlte/core'
  import { OrbitControls } from '@threlte/extras'
  import { Color, PMREMGenerator, Vector3 } from 'three'
  import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
  import GuitarModel from './GuitarModel.svelte'
  import { VIEWS } from './config.js'

  let { model, config, view } = $props()

  const { scene, renderer } = useThrelte()

  let camera = $state.raw(null)
  let controls = $state.raw(null)

  // Spiegelungen auf Lack und Metall
  $effect(() => {
    const pmrem = new PMREMGenerator(renderer)
    const env = pmrem.fromScene(new RoomEnvironment(), 0.04)
    scene.environment = env.texture
    return () => {
      scene.environment = null
      env.dispose()
      pmrem.dispose()
    }
  })

  $effect(() => {
    scene.background = new Color(config.dark ? '#16181c' : '#e4e6ea')
    scene.environmentIntensity = config.dark ? 0.5 : 1
  })

  // Kamera fährt langsam zur gewählten Perspektive
  let goal = null
  let first = true

  $effect(() => {
    const v = VIEWS[view.id]
    if (!camera || !controls || !v) return
    goal = { pos: new Vector3(...v.pos), target: new Vector3(...v.target) }
    if (first) {
      first = false
      camera.position.copy(goal.pos)
      controls.target.copy(goal.target)
      controls.update()
      goal = null
    }
  })

  $effect(() => {
    if (!controls) return
    const stop = () => (goal = null)
    controls.addEventListener('start', stop)
    return () => controls.removeEventListener('start', stop)
  })

  useTask(() => {
    if (!goal || !camera || !controls) return
    camera.position.lerp(goal.pos, 0.08)
    controls.target.lerp(goal.target, 0.08)
    controls.update()
    if (camera.position.distanceTo(goal.pos) < 0.005) goal = null
  })

  export function zoom(factor) {
    if (!camera || !controls) return
    const offset = camera.position.clone().sub(controls.target)
    offset.multiplyScalar(factor)
    camera.position.copy(controls.target).add(offset)
    controls.update()
  }
</script>

<T.PerspectiveCamera makeDefault bind:ref={camera} position={[1.05, 0.8, 2.25]} fov={35} near={0.05} far={60}>
  <OrbitControls bind:ref={controls} enableDamping minDistance={0.25} maxDistance={4.5} />
</T.PerspectiveCamera>

<T.DirectionalLight
  position={[2.5, 3.5, 3]}
  intensity={config.dark ? 2 : 2.4}
  castShadow
  shadow.mapSize.width={2048}
  shadow.mapSize.height={2048}
  shadow.bias={-0.0004}
  shadow.normalBias={0.02}
/>
<T.DirectionalLight position={[-3, 1.5, 2]} intensity={0.8} />

<!-- Boden, zeigt nur den Schatten -->
<T.Mesh rotation.x={-Math.PI / 2} position.y={0.001} receiveShadow>
  <T.CircleGeometry args={[4, 64]} />
  <T.ShadowMaterial transparent opacity={0.3} />
</T.Mesh>

<GuitarModel {model} {config} />
