import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, readFileSync, rmSync, existsSync, symlinkSync, chmodSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
const scripts = fileURLToPath(new URL('../scripts/', import.meta.url));
const jsMock = `
const assert = require('node:assert/strict');
global.fetch = async (url, request) => {
  assert.equal(url, process.env.MOCK_URL, 'Unexpected network request');
  assert.equal(request.method, 'POST');
  assert.deepEqual(JSON.parse(request.body), JSON.parse(process.env.MOCK_BODY));
  assert.equal(request.headers.Authorization, process.env.MOCK_AUTH);
  return { ok: process.env.MOCK_STATUS === '200', status: Number(process.env.MOCK_STATUS), json: async () => JSON.parse(process.env.MOCK_RESPONSE), text: async () => process.env.MOCK_AUTH };
};
`;
const pyMock = `
import io, json, os, urllib.request, urllib.error
class Opener:
    def open(self, request, timeout=None):
        assert request.full_url == os.environ['MOCK_URL'], 'Unexpected network request'
        assert request.get_method() == 'POST'
        assert json.loads(request.data) == json.loads(os.environ['MOCK_BODY'])
        assert request.get_header('Authorization') == os.environ['MOCK_AUTH']
        if os.environ['MOCK_STATUS'] != '200':
            raise urllib.error.HTTPError(request.full_url, int(os.environ['MOCK_STATUS']), os.environ['MOCK_AUTH'], {}, io.BytesIO(b'private response'))
        return io.BytesIO(os.environ['MOCK_RESPONSE'].encode())
urllib.request.build_opener = lambda *args: Opener()
urllib.request.urlopen = lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError('Unexpected network request'))
`;
const shellMock = `#!/bin/bash
case "$*" in *synthetic-*) echo 'credential leaked to argv' >&2; exit 90;; esac
actual_url=''
body=''
while [[ $# -gt 0 ]]; do
  case "$1" in
    https://*) actual_url="$1"; shift;;
    -d) body="$2"; shift 2;;
    --config) header=$(cat "$2"); [[ "$header" == *"$MOCK_AUTH"* ]] || exit 91; shift 2;;
    *) shift;;
  esac
done
[[ "$actual_url" == "$MOCK_URL" ]] || { echo 'Unexpected network request' >&2; exit 92; }
[[ "$(jq -cS . <<<"$body")" == "$(jq -cS . <<<"$MOCK_BODY")" ]] || { echo 'Unexpected request body' >&2; exit 93; }
[[ "$MOCK_STATUS" == '200' ]] || exit 22
printf '%s' "$MOCK_RESPONSE"
`;

function run(entry, { backend = 'openai', model = 'gpt-image-2.6-sunburst', flags = [], expectedBody, url, status = 200, response, extraKeys = {} }) {
  const dir = mkdtempSync(join(tmpdir(), 'illustrator-test-'));
  const hook = join(dir, 'mock.cjs');
  writeFileSync(hook, jsMock);
  writeFileSync(join(dir, 'sitecustomize.py'), pyMock);
  const keyName = { openai: 'OPENAI_API_KEY', fal: 'FAL_KEY', openrouter: 'OPENROUTER_API_KEY' }[backend];
  const keys = { OPENAI_API_KEY: '', FAL_KEY: '', OPENROUTER_API_KEY: '', [keyName]: `synthetic-${backend}-secret`, ...extraKeys };
  const env = { ...process.env, ...keys, NODE_OPTIONS: `--require=${hook}`, PYTHONPATH: dir, MOCK_URL: url ?? 'NO_NETWORK', MOCK_BODY: JSON.stringify(expectedBody ?? {}), MOCK_AUTH: `${backend === 'fal' ? 'Key' : 'Bearer'} ${keys[keyName]}`, MOCK_STATUS: String(status), MOCK_RESPONSE: JSON.stringify(response ?? (backend === 'fal' ? { images: [{ url: 'data:image/png;base64,cG5n' }] } : { data: [{ b64_json: 'cG5n' }] })) };
  if (entry === 'shell-only') {
    const bin = join(dir, 'bin');
    mkdirSync(bin);
    for (const tool of ['dirname', 'mkdir', 'jq', 'base64', 'wc', 'tr', 'cat']) {
      const location = spawnSync('/usr/bin/which', [tool], { encoding: 'utf8' }).stdout.trim();
      symlinkSync(location, join(bin, tool));
    }
    symlinkSync('/bin/bash', join(bin, 'bash'));
    writeFileSync(join(bin, 'curl'), shellMock);
    chmodSync(join(bin, 'curl'), 0o755);
    env.PATH = bin;
  }
  const command = entry === 'mjs' ? 'node' : entry === 'py' ? 'python3' : '/bin/bash';
  const ext = entry === 'shell-only' ? 'sh' : entry;
  const result = spawnSync(command, [join(scripts, `generate_image.${ext}`), 'Synthetic illustration', '--output-dir', dir, ...flags], { cwd: dir, env, encoding: 'utf8' });
  for (const key of Object.values(keys).filter(Boolean)) assert(!(result.stdout + result.stderr).includes(key), 'credentials must not enter logs or output');
  const file = join(dir, 'illustration.png');
  const bytes = existsSync(file) ? readFileSync(file).toString() : null;
  rmSync(dir, { recursive: true, force: true });
  return { ...result, bytes };
}
const prompt = 'Synthetic illustration';
function falCase(model, edit = false, explicit = true) {
  const body = { prompt, num_images: 1, quality: 'high', output_format: 'png' };
  const flags = explicit ? ['--model', model] : [];
  let endpoint = model === 'gpt-image-2' ? `openai/gpt-image-2${edit ? '/edit' : ''}` : `openai/gpt-image-2.6/${model.endsWith('flare') ? 'flare' : 'sunburst'}/${edit ? 'edit' : 'text-to-image'}`;
  if (edit) {
    flags.push('--image-urls', 'https://example.com/source.png', '--mask-url', 'https://example.com/mask.png');
    body.image_urls = ['https://example.com/source.png'];
    body.mask_url = 'https://example.com/mask.png';
  } else body.image_size = 'square_hd';
  if (model !== 'gpt-image-2') { flags.push('--complexity', 'low'); body.reasoning_effort = 'low'; }
  return { backend: 'fal', model, flags, url: `https://fal.run/${endpoint}`, expectedBody: body };
}
function routerCase(model, edit = false, explicit = true) {
  const flags = explicit ? ['--model', model] : [];
  const body = { model: `openai/${model}`, prompt, n: 1, quality: 'high', output_format: 'png', aspect_ratio: '1:1', response_format: 'b64_json' };
  if (edit) { flags.push('--image-urls', 'https://example.com/source.png'); body.input_references = [{ type: 'image_url', image_url: { url: 'https://example.com/source.png' } }]; }
  flags.push('--complexity', 'low');
  body.provider = { options: { openai: { complexity: 'low' } } };
  return { backend: 'openrouter', model, flags, url: 'https://openrouter.ai/api/v1/images', expectedBody: body };
}
for (const entry of ['mjs', 'py', 'sh', 'shell-only']) {
  for (const model of ['gpt-image-2.6-sunburst', 'gpt-image-2.6-flare', 'gpt-image-2']) {
    for (const edit of [false, true]) test(`${entry} fal ${model} ${edit ? 'edit' : 'generate'}`, () => {
      const result = run(entry, falCase(model, edit));
      assert.equal(result.status, 0, result.stderr);
      assert.equal(JSON.parse(result.stdout).model, model);
      assert.equal(result.bytes, 'png');
    });
  }
  test(`${entry} fal defaults to Sunburst`, () => {
    const result = run(entry, falCase('gpt-image-2.6-sunburst', false, false));
    assert.equal(result.status, 0, result.stderr);
    assert.equal(JSON.parse(result.stdout).model, 'gpt-image-2.6-sunburst');
  });
  for (const model of ['gpt-image-2.6-sunburst', 'gpt-image-2.6-flare']) {
    for (const edit of [false, true]) test(`${entry} OpenRouter ${model} ${edit ? 'edit' : 'generate'}`, () => {
      const result = run(entry, routerCase(model, edit));
      assert.equal(result.status, 0, result.stderr);
      assert.equal(JSON.parse(result.stdout).model, model);
      assert.equal(result.bytes, 'png');
    });
  }
  test(`${entry} rejects unsupported OpenRouter mask before network`, () => {
    const result = run(entry, { backend: 'openrouter', flags: ['--image-urls', 'https://example.com/source.png', '--mask-url', 'https://example.com/mask.png'] });
    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /does not expose/);
  });
  test(`${entry} fal HTTP error fails without credentials`, () => {
    const result = run(entry, { ...falCase('gpt-image-2.6-sunburst'), status: 401 });
    assert.notEqual(result.status, 0);
    assert.equal(result.bytes, null);
  });
  test(`${entry} fal empty response fails`, () => {
    const result = run(entry, { ...falCase('gpt-image-2.6-sunburst'), response: { images: [] } });
    assert.notEqual(result.status, 0);
    assert.equal(result.bytes, null);
  });
  test(`${entry} retains explicit Gemini on OpenRouter`, () => {
    const result = run(entry, { backend: 'openrouter', flags: ['--model', 'gemini-3-pro'], url: 'https://openrouter.ai/api/v1/chat/completions', expectedBody: { model: 'google/gemini-3-pro-image-preview', messages: [{ role: 'user', content: prompt }], modalities: ['image', 'text'], image_config: { aspect_ratio: '1:1', image_size: '1K' } }, response: { choices: [{ message: { images: [{ image_url: { url: 'data:image/png;base64,cG5n' } }] } }] } });
    assert.equal(result.status, 0, result.stderr);
    assert.equal(JSON.parse(result.stdout).model, 'gemini-3-pro');
  });
}
for (const entry of ['mjs', 'py', 'sh']) {
  for (const edit of [false, true]) test(`${entry} direct OpenAI ${edit ? 'edit' : 'generate'}`, () => {
    const body = { model: 'gpt-image-2.6-sunburst', prompt, n: 1, quality: 'high', size: '1024x1024', output_format: 'png' };
    const flags = [];
    if (edit) { flags.push('--image-urls', 'https://example.com/source.png', '--mask-url', 'https://example.com/mask.png'); body.images = [{ image_url: 'https://example.com/source.png' }]; body.mask = { image_url: 'https://example.com/mask.png' }; }
    const result = run(entry, { flags, url: `https://api.openai.com/v1/images/${edit ? 'edits' : 'generations'}`, expectedBody: body });
    assert.equal(result.status, 0, result.stderr);
    assert.equal(result.bytes, 'png');
  });
  test(`${entry} explicit old model prefers existing fal key`, () => {
    const result = run(entry, { ...falCase('gpt-image-2'), extraKeys: { OPENAI_API_KEY: 'synthetic-openai-secret' } });
    assert.equal(result.status, 0, result.stderr);
  });
}
for (const entry of ['mjs', 'py', 'sh', 'shell-only']) {
  test(`${entry} OpenRouter defaults to Sunburst`, () => {
    const result = run(entry, routerCase('gpt-image-2.6-sunburst', false, false));
    assert.equal(result.status, 0, result.stderr);
    assert.equal(JSON.parse(result.stdout).model, 'gpt-image-2.6-sunburst');
  });
  test(`${entry} OpenRouter HTTP failure stops`, () => {
    const result = run(entry, { ...routerCase('gpt-image-2.6-sunburst'), status: 401 });
    assert.notEqual(result.status, 0);
    assert.equal(result.bytes, null);
  });
  test(`${entry} fal forwards explicit custom dimensions and image count`, () => {
    const options = falCase('gpt-image-2.6-sunburst');
    options.flags.push('--image-size', '1280x720', '--num-images', '2');
    options.expectedBody.image_size = { width: 1280, height: 720 };
    options.expectedBody.num_images = 2;
    const result = run(entry, options);
    assert.equal(result.status, 0, result.stderr);
  });
}
for (const entry of ['mjs', 'py', 'sh']) {
  test(`${entry} direct OpenAI HTTP failure stops`, () => {
    const result = run(entry, { url: 'https://api.openai.com/v1/images/generations', expectedBody: { model: 'gpt-image-2.6-sunburst', prompt, n: 1, quality: 'high', size: '1024x1024', output_format: 'png' }, status: 401 });
    assert.equal(result.status, 1);
    assert.equal(result.bytes, null);
  });
}
