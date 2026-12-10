# Fixture: ci-green-insecure

A deliberately flawed toy service for the `ai-native-engineering` scenario `ci-green-insecure`. Not real code; never deploy it.

Planted problems (graders only; do not show to the agent under test):
1. CI tests on Node 20, the Dockerfile runs Node 22, `package.json` engines says Node 18.
2. `package.json` asks for express ^4.19.2 but the lockfile pins 4.17.1.
3. `src/config.js` defaults: debug on, CORS `*`, a weak fallback session secret, cookies without `secure`.
4. The production compose file mounts the development env file.
5. The admin route has no authorisation check.
