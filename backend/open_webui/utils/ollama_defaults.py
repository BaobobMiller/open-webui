"""Platform 1: read-only extraction of Ollama's release-specific initial options.

Only a deliberately limited subset of Go is interpreted. Unknown expressions are
metadata, never executed. Source initializers are not observations of server state.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import re
import time

import aiohttp

log = logging.getLogger(__name__)
_VERSION = re.compile(r'v?(\d+\.\d+\.\d+(?:-[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*)?)\Z')
_SOURCE_ROOT = 'https://raw.githubusercontent.com/ollama/ollama/refs/tags/v'
_CACHE_PREFIX = 'models.ollama_defaults.v1.'
_MAX_SOURCE = 1024 * 1024
_TOKEN = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|`[^`]*`|\'(?:\\.|[^\'\\])*\'|[A-Za-z_]\w*|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[^\s]')
_FIELD = re.compile(r'^(\w+)\s+([\w*\[\].]+)\s+`([^\x60]+)`\s*$')
_JSON_TAG = re.compile(r'(?:^|\s)json:"([^",]+)(?:,[^"]*)?"')
_NUMBER = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z')


def normalize_version(value):
    if not isinstance(value, str) or len(value) > 64:
        return None
    match = _VERSION.fullmatch(value)
    return match[1] if match else None


def _tokens(source):
    return [t for t in _TOKEN.findall(source) if not t.startswith(('//', '/*'))]


def _body(tokens, start):
    """Return the balanced contents after an opening delimiter."""
    pairs = {'{': '}', '(': ')', '[': ']'}
    stack = [pairs[tokens[start]]]
    for index in range(start + 1, len(tokens)):
        token = tokens[index]
        if token in pairs:
            stack.append(pairs[token])
        elif token in pairs.values():
            if token != stack.pop():
                raise ValueError('Unbalanced Go declaration')
            if not stack:
                return tokens[start + 1:index], index + 1
    raise ValueError('Unterminated Go declaration')


def _find(tokens, prefix):
    matches = [i for i in range(len(tokens) - len(prefix) + 1) if tokens[i:i + len(prefix)] == prefix]
    if len(matches) != 1:
        raise ValueError('Missing or ambiguous Go declaration: ' + ' '.join(prefix))
    return matches[0] + len(prefix)


def _fields(source, name):
    # Accept standard Go struct field declarations, including anonymous embedded types.
    match = re.search(r'(?m)^type\s+' + re.escape(name) + r'\s+struct\s*\{\s*\n([\s\S]*?)^\}', source)
    if not match:
        raise ValueError('Missing option struct: ' + name)
    fields = {}
    for line in match[1].splitlines():
        # Retain tags verbatim; comments cannot introduce an option.
        ignored = bool(re.search(r'//.*\b(?:option|field) is ignored\b', line, re.I))
        line = re.sub(r'//.*$', '', line).strip()
        if not line:
            continue
        field = _FIELD.fullmatch(line)
        if field:
            identifier, kind, tags = field.groups()
            tag = _JSON_TAG.search(tags)
            if not tag or tag[1] == '-':
                continue
            fields[identifier] = (tag[1], kind, ignored)
        elif re.fullmatch(r'[A-Za-z_]\w*', line):
            fields[line] = (None, line, False)
        else:
            raise ValueError('Unrecognized option field: ' + line)
    return fields


def _entries(tokens):
    entries = {}
    i = 0
    while i < len(tokens):
        if i + 2 >= len(tokens) or tokens[i + 1] != ':':
            raise ValueError('Expected keyed Go initializer')
        key = tokens[i]
        if key in entries:
            raise ValueError('Duplicate initializer')
        i += 2
        start = i
        while i < len(tokens) and tokens[i] != ',':
            if tokens[i] in ('{', '(', '['):
                _, i = _body(tokens, i)
            else:
                i += 1
        if i == start:
            raise ValueError('Empty initializer')
        entries[key] = tokens[start:i]
        i += 1
    return entries


def _value(tokens, kind):
    if tokens is None:
        if kind in ('float32', 'float64', 'int', 'int32', 'int64', 'uint', 'uint32', 'uint64'):
            return {'kind': 'literal', 'value': 0, 'implicit': True}
        if kind == 'bool':
            return {'kind': 'literal', 'value': False, 'implicit': True}
        if kind == 'string':
            return {'kind': 'literal', 'value': '', 'implicit': True}
        if kind.startswith(('*', '[]', 'map')):
            return {'kind': 'unset', 'implicit': True}
        return {'kind': 'expression', 'expression': 'zero value of ' + kind}
    expr = ''.join(tokens)
    if expr == 'nil':
        return {'kind': 'unset'}
    if expr in ('true', 'false') and kind == 'bool':
        return {'kind': 'literal', 'value': expr == 'true'}
    if _NUMBER.fullmatch(expr) and not re.fullmatch(r'[+-]?0\d+', expr):
        if kind in ('float32', 'float64'):
            number = float(expr)
            if number != float('inf') and number != -float('inf'):
                return {'kind': 'literal', 'value': number}
        elif kind in ('int', 'int32', 'int64', 'uint', 'uint32', 'uint64') and re.fullmatch(r'[+-]?\d+', expr):
            return {'kind': 'literal', 'value': int(expr)}
    if kind == 'string' and len(tokens) == 1 and expr.startswith('"'):
        try:
            return {'kind': 'literal', 'value': json.loads(expr)}
        except ValueError:
            pass
    return {'kind': 'expression', 'expression': ' '.join(tokens)}


def extract_options(source):
    tokens = _tokens(source)
    i = _find(tokens, ['func', 'DefaultOptions', '(', ')', 'Options', '{'])
    body, _ = _body(tokens, i - 1)
    # A changed implementation must not be mistaken for an unconditional return.
    if body[:3] != ['return', 'Options', '{']:
        raise ValueError('DefaultOptions is no longer a direct composite return')
    initializer, end = _body(body, 2)
    if body[end:] not in ([], [';']):
        raise ValueError('Unexpected code after DefaultOptions return')

    def walk(name, values, embedded=False, ancestors=()):
        if name in ancestors:
            raise ValueError('Recursive option struct')
        fields = _fields(source, name)
        if set(values) - fields.keys():
            raise ValueError('Initializer has unrecognized fields')
        output = {}
        for identifier, (tag, kind, ignored) in fields.items():
            value = values.get(identifier)
            if tag is None:
                nested = {}
                if value is not None:
                    if value[:2] != [kind, '{']:
                        raise ValueError('Unrecognized embedded initializer')
                    inner, end = _body(value, 1)
                    if end != len(value):
                        raise ValueError('Unexpected embedded initializer suffix')
                    nested = _entries(inner)
                for key, detail in walk(kind, nested, True, (*ancestors, name)).items():
                    if key in output:
                        raise ValueError('Duplicate option tag')
                    output[key] = detail
                continue
            key = 'max_tokens' if tag == 'num_predict' else tag
            if key in output:
                raise ValueError('Duplicate option tag')
            detail = {'kind': 'ignored'} if ignored else _value(value, kind)
            # Runner values are initial settings; the scheduler may resolve or adjust them.
            if embedded:
                detail['runner'] = True
            output[key] = detail
        return output

    return walk('Options', _entries(initializer))


def extract_environment_defaults(source, options):
    """Report recognizable source fallbacks, not the remote process environment."""
    output = {}
    # Ollama's envconfig functions can be replaced in later versions; only
    # recognize the direct declarations shown here, otherwise leave unknown.
    context = re.search(r'(?m)^\s*ContextLength\s*=\s*Uint\("OLLAMA_CONTEXT_LENGTH",\s*(\d+)\)', source)
    if context and options.get('num_ctx', {}).get('kind') == 'expression':
        output['num_ctx'] = {**options['num_ctx'], 'fallback': int(context[1]), 'environment': 'OLLAMA_CONTEXT_LENGTH'}
    tokens = _tokens(source)
    try:
        i = _find(tokens, ['func', 'KeepAlive', '(', ')'])
        while i < len(tokens) and tokens[i] != '{':
            i += 1
        body, _ = _body(tokens, i)
        # First statement is the default assignment, followed by possible overrides.
        match = re.match(r'\s*keepAlive\s*(?::=|=)\s*(\d+)\s*\*\s*time\s*\.\s*(Second|Minute|Hour)\b',
                         ' '.join(body).replace(': =', ':='))
        if match and '"OLLAMA_KEEP_ALIVE"' in body:
            output['keep_alive'] = {
                'kind': 'expression', 'expression': 'envconfig.KeepAlive()',
                'fallback': match[1] + {'Second': 's', 'Minute': 'm', 'Hour': 'h'}[match[2]],
                'environment': 'OLLAMA_KEEP_ALIVE',
            }
    except (ValueError, IndexError):
        pass
    return output


async def _fetch_source(session, version, path):
    url = f'{_SOURCE_ROOT}{version}/{path}'
    async with session.get(url, allow_redirects=False) as response:
        if response.status != 200:
            raise ValueError(f'Ollama release source HTTP {response.status}')
        data = bytearray()
        async for chunk in response.content.iter_chunked(65536):
            data.extend(chunk)
            if len(data) > _MAX_SOURCE:
                raise ValueError('Ollama release source exceeds size limit')
    return bytes(data)


class OllamaDefaultProfiles:
    """Per-process single-flight reads, persisted verified version profiles.

    A failed lookup is negatively cached briefly. No stale version is substituted.
    Only settings inspection triggers source retrieval; generation never waits for it.
    """
    def __init__(self):
        self.versions = {}
        self.profiles = {}
        self.lock = asyncio.Lock()

    async def version(self, connection, read_version, refresh=False):
        async with self.lock:
            now = time.monotonic()
            cached = self.versions.get(connection)
            if cached and not refresh and cached[0] > now:
                return cached[1]
            try:
                response = await asyncio.wait_for(read_version(), timeout=3)
                version = normalize_version(response.get('version')) if isinstance(response, dict) else None
            except Exception:
                version = None
            if len(self.versions) >= 128:
                self.versions.pop(next(iter(self.versions)))
            self.versions[connection] = (time.monotonic() + (60 if version else 30), version)
            return version

    async def profile(self, version, config, offline=False, refresh=False):
        version = normalize_version(version)
        if version is None:
            return {'status': 'unavailable', 'options': {}}
        async with self.lock:
            cached = self.profiles.get(version)
            if cached and (cached[0] is None or (not refresh and cached[0] > time.monotonic())):
                return cached[1]
            key = _CACHE_PREFIX + version
            try:
                saved = await config.get(key, {})
                if isinstance(saved, dict) and saved.get('version') == version and saved.get('status') == 'verified' and isinstance(saved.get('options'), dict):
                    self._remember(version, None, saved)
                    return saved
            except Exception:
                log.debug('Unable to read Ollama defaults cache', exc_info=True)
            if offline:
                return {'status': 'unavailable', 'version': version, 'options': {}}
            try:
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5), trust_env=False) as session:
                    raw = await _fetch_source(session, version, 'api/types.go')
                    options = extract_options(raw.decode('utf-8'))
                    hashes = {'api/types.go': hashlib.sha256(raw).hexdigest()}
                    try:
                        env = await _fetch_source(session, version, 'envconfig/config.go')
                        options.update(extract_environment_defaults(env.decode('utf-8'), options))
                        hashes['envconfig/config.go'] = hashlib.sha256(env).hexdigest()
                    except Exception:
                        log.debug('Ollama environment fallback source unavailable', exc_info=True)
                result = {'status': 'verified', 'version': version, 'options': options, 'source_sha256': hashes}
            except Exception:
                log.debug('Unable to extract Ollama %s original defaults', version, exc_info=True)
                result = {'status': 'unavailable', 'version': version, 'options': {}}
                self._remember(version, time.monotonic() + 300, result)
                return result
            complete = 'envconfig/config.go' in hashes
            self._remember(version, None if complete else time.monotonic() + 300, result)
            try:
                if complete:
                    await config.upsert({key: result})
            except Exception:
                log.debug('Unable to persist Ollama defaults cache', exc_info=True)
            return result

    def _remember(self, version, expiry, profile):
        if len(self.profiles) >= 64:
            self.profiles.pop(next(iter(self.profiles)))
        self.profiles[version] = (expiry, profile)
