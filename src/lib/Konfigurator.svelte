<script>
  import { Canvas } from '@threlte/core'
  import { onMount } from 'svelte'
  import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
  import Scene from './Scene.svelte'
  import { OPTIONS, DEFAULT_CONFIG, VIEWS } from './config.js'

  let { modelUrl } = $props()

  let model = $state.raw(null)
  let progress = $state(0)
  let error = $state('')
  let config = $state({ ...DEFAULT_CONFIG })
  let view = $state.raw({ id: 'gesamt', n: 0 })
  let scene = $state()

  onMount(() => {
    new GLTFLoader().load(
      modelUrl,
      (gltf) => (model = gltf.scene),
      (e) => {
        if (e.lengthComputable) progress = e.loaded / e.total
      },
      () => (error = 'Das Modell konnte nicht geladen werden.')
    )
  })

  const selectView = (id) => (view = { id, n: view.n + 1 })
</script>

<div class="konfigurator" class:dark={config.dark}>
  <div class="stage">
    <Canvas shadows renderMode="always">
      {#if model}
        <Scene bind:this={scene} {model} {config} {view} />
      {/if}
    </Canvas>

    {#if !model}
      <div class="loading">
        {#if error}
          <p>{error}</p>
        {:else}
          <p>Lade 3D-Modell … {Math.round(progress * 100)} %</p>
          <div class="bar"><div style:width="{progress * 100}%"></div></div>
        {/if}
      </div>
    {/if}

    <div class="views">
      {#each Object.entries(VIEWS) as [id, v]}
        <button class:active={view.id === id} onclick={() => selectView(id)}>{v.label}</button>
      {/each}
    </div>

    <div class="zoom">
      <button onclick={() => scene?.zoom(0.8)}>+</button>
      <button onclick={() => scene?.zoom(1.25)}>−</button>
    </div>
  </div>

  <div class="panel">
    <h2>Konfiguration</h2>

    <h3>Form</h3>
    <label>
      Breite
      <input type="range" min="0" max="1" step="0.01" bind:value={config.width} />
    </label>
    <label>
      Tiefe
      <input type="range" min="0" max="1" step="0.01" bind:value={config.depth} />
    </label>

    {#each Object.entries(OPTIONS) as [key, group]}
      <h3>{group.label}</h3>
      <div class="choices">
        {#each group.items as item}
          <button class:selected={config[key] === item.id} onclick={() => (config[key] = item.id)}>
            <span class="dot" style:background={item.swatch}></span>{item.label}
          </button>
        {/each}
      </div>
    {/each}

    <h3>Sonstiges</h3>
    <label class="check"><input type="checkbox" bind:checked={config.stand} /> Ständer anzeigen</label>
    <label class="check"><input type="checkbox" bind:checked={config.dark} /> Dunkler Hintergrund</label>
    <button class="reset" onclick={() => Object.assign(config, DEFAULT_CONFIG)}>Zurücksetzen</button>
  </div>
</div>
