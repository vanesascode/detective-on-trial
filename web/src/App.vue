<script setup lang="ts">
import { onMounted, ref } from "vue";

import { checkDatabase } from "./gameApi";

const status = ref("comprobando");
const help = ref("");

onMounted(async () => {
  const check = await checkDatabase();
  if (check.status === "connected") {
    status.value = "conectada";
  } else if (check.status === "disconnected") {
    status.value = "sin conexión";
    help.value = check.help;
  } else {
    status.value = "sin comprobar";
    help.value =
      "El servidor no contesta. Mire si hay un error en la terminal del servidor y recargue la página.";
  }
});
</script>

<template>
  <main>
    <h1>Detective on Trial</h1>
    <div role="status">
      <p>Base de datos: {{ status }}</p>
      <p v-if="help" class="small">{{ help }}</p>
    </div>
  </main>
</template>
