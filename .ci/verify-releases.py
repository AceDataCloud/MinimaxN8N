import base64
import hashlib
import json
from pathlib import Path
import sys
import tarfile
from urllib.parse import quote, urlsplit
from urllib.request import urlopen


def fetch(url, expected_host):
    with urlopen(url, timeout=30) as response:
        assert urlsplit(response.geturl()).hostname == expected_host
        return response.read()


def github(target, path):
    url = f'https://raw.githubusercontent.com/AceDataCloud/{target["repo"]}/{target["git_head"]}/{path}'
    return fetch(url, 'raw.githubusercontent.com')


def verify(target, root):
    name = target['package']
    version = target['version']
    encoded_package = quote(name, safe='')
    registry = 'https://registry.npmjs.org'
    packument_url = f'{registry}/{encoded_package}'
    packument = json.loads(fetch(packument_url, 'registry.npmjs.org'))
    release = packument['versions'][version]
    assert release['name'] == name and release['version'] == version
    assert release['gitHead'] == target['git_head']
    dist = release['dist']
    attestation_url = dist['attestations']['url']
    assert urlsplit(attestation_url).netloc == 'registry.npmjs.org'
    attestation = json.loads(fetch(attestation_url, 'registry.npmjs.org'))
    assert any(item.get('predicateType') == 'https://slsa.dev/provenance/v1' for item in attestation['attestations'])
    archive = fetch(dist['tarball'], 'registry.npmjs.org')
    assert dist['shasum'] == hashlib.sha1(archive).hexdigest()
    assert dist['integrity'] == 'sha512-' + base64.b64encode(hashlib.sha512(archive).digest()).decode()
    directory = root / target['slug']
    directory.mkdir()
    file = directory / 'package.tgz'
    file.write_bytes(archive)
    with tarfile.open(file) as package:
        manifest = json.load(package.extractfile('package/package.json'))
        assert manifest['name'] == name and manifest['version'] == version
        assert not manifest.get('dependencies'), 'Unexpected additional runtime dependencies'
        assert len(manifest['n8n']['nodes']) == len(manifest['n8n']['credentials']) == 1
        for entry in manifest['n8n']['nodes'] + manifest['n8n']['credentials']:
            assert package.getmember(f'package/{entry}').isfile()
    workflow = json.loads(github(target, target['workflow_file']))
    assert workflow['id'] == target['workflow_id']
    assert set(node['type'] for node in workflow['nodes']) == {
        f'{name}.{target["node_type"]}', 'n8n-nodes-base.manualTrigger',
    }
    node, = [node for node in workflow['nodes'] if node['type'] != 'n8n-nodes-base.manualTrigger']
    assert node['typeVersion'] == target['node_version'] and 'credentials' not in node
    assert (node['parameters']['resource'], node['parameters']['operation']) == ('task', 'get')
    assert workflow.get('active') is not True
    (directory / 'workflow.json').write_text(json.dumps(workflow) + '\n')
    receipt = {**target, 'sha256': hashlib.sha256(archive).hexdigest(),
               'npm_sri_sha512': dist['integrity'], 'npm_attestation_http': 200,
               'npm_attestation_url': attestation_url, 'credential_free_source_workflow': True,
               'npm_tarball_url': dist['tarball']}
    (directory / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(f'{name}@{version} matched registry integrity, exact gitHead and SLSA bundle')


config, root, slug = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
target, = [target for target in json.loads(config.read_text()) if target['slug'] == slug]
verify(target, root)
