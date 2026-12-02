<script>
  import Konfigurator from './lib/Konfigurator.svelte'

  const modelUrl = `${import.meta.env.BASE_URL}models/guitar.glb`
</script>

<h1>Gitarren-Konfigurator</h1>
<Konfigurator {modelUrl} />
