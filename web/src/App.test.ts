import { flushPromises, mount } from "@vue/test-utils";
import { afterEach, expect, test, vi } from "vitest";

import App from "./App.vue";

afterEach(() => vi.unstubAllGlobals());

async function statusWhenServer(answers: () => Promise<Response>) {
  vi.stubGlobal("fetch", vi.fn(answers));
  const page = mount(App);
  await flushPromises();
  return page.get('[role="status"]').text();
}

test("says that the database is connected", async () => {
  const status = await statusWhenServer(async () =>
    Response.json({ database: "connected" }),
  );
  expect(status).toBe("Base de datos: conectada");
});

test("says there is no connection and what the server suggests checking", async () => {
  const status = await statusWhenServer(async () =>
    Response.json(
      { detail: "Mire si Supabase está en pausa." },
      { status: 503 },
    ),
  );
  expect(status).toContain("Base de datos: sin conexión");
  expect(status).toContain("Mire si Supabase está en pausa.");
});

test.each([
  ["the proxy finds nobody", async () => new Response("", { status: 502 })],
  ["the network fails", () => Promise.reject(new TypeError("Failed to fetch"))],
])("says that the server does not answer when %s", async (_case, answers) => {
  const status = await statusWhenServer(answers);
  expect(status).toContain("Base de datos: sin comprobar");
  expect(status).toContain("El servidor no contesta.");
});
