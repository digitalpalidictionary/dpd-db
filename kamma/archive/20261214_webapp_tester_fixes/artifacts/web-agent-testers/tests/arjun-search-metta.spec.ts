// Compiled by web-agent-testers from an Explore-Compile-Replay trace.
// https://github.com/pierridotite/web-agent-testers
// Trace: arjun-search-metta
// Trace hash: sha256:dd7f32332409594f59058aa51536dcf0e4318d042627d25d42ae8652e88fe960
// Do not edit by hand. Change the trace and compile again.
// Run: BASE_URL=https://your.site npx playwright test <this file>
import { test, expect, devices } from "@playwright/test";

test.use({
  ...devices["Galaxy S24"],
  locale: "en-IN",
  contrast: "more",
  baseURL: process.env.BASE_URL ?? "https://dpdict.net",
});

test("arjun: Reach the main action of the site as fast as possible and report what slows him down.", async ({ page }) => {
  await test.step("s1: Open the site", async () => {
    await page.goto("/");
  });
  await test.step("s2", async () => {
    await page.getByRole("textbox", { name: "search", exact: true }).fill("metta");
  });
  await test.step("s3", async () => {
    await page.keyboard.press("Enter");
  });
  await test.step("s4", async () => {
    await page.getByRole("link", { name: "metta 1", exact: true }).click();
  });
});
