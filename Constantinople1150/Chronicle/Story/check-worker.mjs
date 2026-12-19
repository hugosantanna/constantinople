// Exploring thousands of inventory and story states should not steal keystrokes.
import { validateStory } from './validate.mjs';
self.addEventListener('message', ({ data: { revision, script } }) => {
    self.postMessage({ revision, check: validateStory(script) });
});
