const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.join('/home/node/.n8n/nodes/node_modules', process.env.PACKAGE_NAME);
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
assert.equal(manifest.name, process.env.PACKAGE_NAME);
assert.equal(manifest.version, process.env.PACKAGE_VERSION);
assert.deepEqual(Object.keys(manifest.dependencies || {}), []);
for (const file of manifest.n8n.nodes) {
  const Constructor = Object.values(require(path.join(root, file))).find((value) => typeof value === 'function');
  const node = new Constructor();
  const metadata = JSON.parse(fs.readFileSync(path.join(root, file.replace(/\.js$/, '.json')), 'utf8'));
  assert.equal(node.description.name, 'minimax');
  assert.equal(node.description.displayName, 'MiniMax H3');
  assert.equal(metadata.node, `${manifest.name}.minimax`);
  assert.ok(metadata.resources.primaryDocumentation.length);
  assert.ok(metadata.resources.credentialDocumentation.length);
  for (const icon of Object.values(node.description.icon)) {
    assert.ok(icon.startsWith('file:'));
    assert.ok(fs.existsSync(path.join(root, path.dirname(file), icon.slice(5))));
  }
  assert.deepEqual(node.description.inputs, ['main']);
  assert.deepEqual(node.description.outputs, ['main']);
  assert.equal(node.description.usableAsTool, true);
}
for (const file of manifest.n8n.credentials) {
  const Constructor = Object.values(require(path.join(root, file))).find((value) => typeof value === 'function');
  const credential = new Constructor();
  const token = credential.properties.find((property) => property.name === 'apiToken');
  assert.equal(token.typeOptions.password, true);
  assert.equal(token.default, '');
  assert.match(credential.authenticate.properties.headers.Authorization, /Bearer/);
  assert.equal(credential.test.request.url, '/minimax/tasks');
  assert.equal(credential.test.request.method, 'POST');
  assert.deepEqual(credential.test.request.body, { action: 'retrieve_batch', ids: [] });
}
console.log('PASS: installed MiniMax node, help, icons and masked credential metadata');
