"""Provider-reported defaults, capability constraints and recoverable configuration errors.

No model weights are loaded by inspection. Keep observed limitations separate from
requested model parameters so a replacement can restore the requested configuration.
"""
from __future__ import annotations

import json
import re
from hashlib import sha256

# Runtime defaults for Platform 1 parameters. These are not provider overrides.
DEFAULT_CHAT_STREAM_RESPONSE = True
DEFAULT_FUNCTION_CALLING = 'native'
DEFAULT_REASONING_TAG_DETECTION = True


def resolve_stream_delta_chunk_size(platform_minimum: int, configured=None) -> int:
    return max(platform_minimum, int(configured or 1))


def platform_parameter_profile(stream_minimum: int, compaction_threshold: int, compaction_cap: int) -> dict:
    """Read-only settings presentation, using the same values as runtime."""
    minimum = resolve_stream_delta_chunk_size(stream_minimum)
    return {
        'defaults': {
            'stream_response': DEFAULT_CHAT_STREAM_RESPONSE,
            'function_calling': DEFAULT_FUNCTION_CALLING,
            'reasoning_tags': DEFAULT_REASONING_TAG_DETECTION,
            'stream_delta_chunk_size': minimum,
            'compact_token_threshold': min(compaction_threshold, compaction_cap),
        },
        'limits': {
            'stream_delta_chunk_size': {'min': minimum},
            'compact_token_threshold': {'max': compaction_cap},
        },
    }


# Each rule independently describes the parameter, provider capability, and correction.
# More provider adapters or constraints can use the same profile and correction pipeline.
RULES = {
    'thinking': {'parameter': 'think', 'capability': 'thinking', 'mode': 'omit',
                 'request_field': 'think', 'reason': 'This model does not support thinking.'},
    'native_tools': {'parameter': 'function_calling', 'capability': 'tools', 'mode': 'force',
                     'value': 'legacy', 'request_field': 'tools', 'requires_nonempty': True,
                     'reason': 'This model does not support native tool calling.'},
}
ERROR_RULES = {
    'thinking': re.compile(r'\b(?:does not|doesn.t|cannot|can.t|not) support(?:s)? thinking\b', re.I),
    'native_tools': re.compile(r'\b(?:does not|doesn.t|cannot|can.t|not) support(?:s)? (?:native )?(?:tools|tool calling|function calling)\b', re.I),
}


def parse_ollama_parameters(raw: str) -> dict:
    """Parse only values actually reported, retaining repeated stop sequences."""
    if not isinstance(raw, str):
        return {}
    result = {}
    for line in (raw or '').splitlines():
        fields = line.strip().split(maxsplit=1)
        if len(fields) != 2:
            continue
        name, value = fields
        if name == 'num_predict':
            name = 'max_tokens'
        try:
            value = json.loads(value)
        except (ValueError, TypeError):
            pass
        if name == 'stop':
            result.setdefault(name, []).append(value)
        else:
            result[name] = value
    return result


def profile_from_ollama(info: dict) -> dict:
    modelfile = info.get('modelfile') or ''
    configured = parse_ollama_parameters('\n'.join(line.strip()[10:] for line in modelfile.splitlines() if line.strip().startswith('PARAMETER '))) if isinstance(modelfile, str) else {}
    reported = parse_ollama_parameters(info.get('parameters') or '')
    native = {**configured, **reported}
    native_sources = {key: 'Model File Default' if key in configured and configured[key] == value else 'Ollama Default' for key, value in native.items()}
    # Ollama show reports the model's declared context size in GGUF metadata.
    # It is a selectable model-specific target, not an implicit num_ctx option.
    model_info = info.get('model_info')
    context_length = None
    if isinstance(model_info, dict):
        architecture = model_info.get('general.architecture')
        if isinstance(architecture, str) and architecture:
            length = model_info.get(f'{architecture}.context_length')
            if type(length) is int and 0 < length <= 2**31 - 1:
                context_length = length
    capabilities = info.get('capabilities')
    known = isinstance(capabilities, list) and bool(capabilities)
    thinking = info.get('thinking')
    options = {}
    restrictions = {}
    for name, rule in RULES.items():
        unsupported = known and rule['capability'] not in capabilities
        if name == 'thinking' and isinstance(thinking, dict):
            values = thinking.get('values')
            if isinstance(values, list) and values:
                unsupported = values == [False]
                options['think'] = values
            if 'default' in thinking:
                native['think'] = thinking['default']
                native_sources['think'] = 'Ollama Default'
        if unsupported:
            restrictions[rule['parameter']] = {**rule, 'source': 'Ollama model capabilities', 'rule': name}
    return {'native': native, 'native_sources': native_sources, 'restrictions': restrictions, 'options': options,
            'model_context_length': context_length}


def ollama_selection_values(profile: dict) -> dict:
    """Values available for an explicit model-source selection, never implicit defaults."""
    native = dict(profile.get('native') or {})
    length = profile.get('model_context_length')
    if native.get('num_ctx') is None and type(length) is int and 0 < length <= 2**31 - 1:
        native['num_ctx'] = length
    return native


def classify_ollama_error(status: int, detail, payload: dict) -> str | None:
    """Only act on explicit provider capability rejections, not transport or auth failures."""
    if status not in (400, 422) or not isinstance(detail, str):
        return None
    for name, pattern in ERROR_RULES.items():
        if not pattern.search(detail):
            continue
        rule = RULES[name]
        field = rule['request_field']
        if rule.get('requires_nonempty'):
            if payload.get(field):
                return name
        elif field in payload or field in (payload.get('options') or {}):
            return name
    return None


def record_restriction(profile: dict, name: str) -> dict:
    rule = RULES[name]
    correction = {**rule, 'source': 'Ollama capability error', 'rule': name}
    profile.setdefault('restrictions', {})[rule['parameter']] = correction
    return correction


def enforce_ollama_payload(payload: dict, profile: dict):
    """Apply provider-level corrections after all local/custom params were expanded."""
    restrictions = profile.get('restrictions', {})
    containers = [payload]
    if isinstance(payload.get('options'), dict):
        containers.append(payload['options'])
    for container in containers:
        container.pop('model_file_params', None)
        for key, restriction in restrictions.items():
            if restriction.get('mode') == 'omit':
                container.pop(key, None)
        for key, allowed in profile.get('options', {}).items():
            if key in container and not any(type(x) is type(container[key]) and x == container[key] for x in allowed):
                container.pop(key, None)


def profile_cache_key(url: str, model: str, revision: str) -> str:
    return 'models.capability_profile.' + sha256(f'{url}\0{model}\0{revision}'.encode()).hexdigest()
