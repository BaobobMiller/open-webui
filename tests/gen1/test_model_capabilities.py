import unittest

from open_webui.utils.model_capabilities import (
    classify_ollama_error, enforce_ollama_payload, parse_ollama_parameters,
    profile_from_ollama, profile_cache_key, record_restriction, ollama_selection_values,
    platform_parameter_profile, resolve_stream_delta_chunk_size,
)


class ModelCapabilityTests(unittest.TestCase):
    def test_platform_defaults_use_runtime_settings(self):
        profile = platform_parameter_profile(4, 90000, 70000)
        self.assertEqual(profile['defaults']['stream_delta_chunk_size'], 4)
        self.assertEqual(profile['defaults']['compact_token_threshold'], 70000)
        self.assertEqual(profile['limits']['stream_delta_chunk_size'], {'min': 4})
        self.assertEqual(profile['limits']['compact_token_threshold'], {'max': 70000})
        self.assertEqual(resolve_stream_delta_chunk_size(4, 2), 4)
        self.assertEqual(resolve_stream_delta_chunk_size(4, 8), 8)
        self.assertEqual(platform_parameter_profile(0, 70000, 90000)['defaults']['stream_delta_chunk_size'], 1)

    def test_reported_defaults_and_sources(self):
        profile = profile_from_ollama({
            'modelfile': 'FROM example\nPARAMETER temperature 0.4\nPARAMETER stop "a"\nPARAMETER stop "b"',
            'parameters': 'temperature 0.4\nnum_predict 100',
            'thinking': {'values': ['low', 'high'], 'default': 'low'},
        })
        self.assertEqual(profile['native'], {
            'temperature': 0.4, 'stop': ['a', 'b'], 'max_tokens': 100, 'think': 'low'
        })
        self.assertEqual(profile['native_sources']['temperature'], 'Model File Default')
        self.assertEqual(profile['native_sources']['max_tokens'], 'Ollama Default')
        self.assertEqual(profile['native_sources']['think'], 'Ollama Default')

    def test_declared_context_is_selectable_but_not_an_implicit_default(self):
        info = {'model_info': {'general.architecture': 'qwen3', 'qwen3.context_length': 40960,
                               'vision.context_length': 2048}}
        profile = profile_from_ollama(info)
        self.assertEqual(profile['model_context_length'], 40960)
        self.assertNotIn('num_ctx', profile['native'])
        self.assertEqual(ollama_selection_values(profile)['num_ctx'], 40960)
        # Explicit model configuration takes precedence over declared capacity.
        profile = profile_from_ollama({**info, 'modelfile': 'FROM example\nPARAMETER num_ctx 8192'})
        self.assertEqual(ollama_selection_values(profile)['num_ctx'], 8192)
        self.assertEqual(profile['native_sources']['num_ctx'], 'Model File Default')

    def test_missing_or_invalid_architecture_context_does_not_invent_value(self):
        for meta in ({}, {'other.context_length': 40960},
                     {'general.architecture': 'qwen3', 'qwen3.context_length': True},
                     {'general.architecture': 'qwen3', 'qwen3.context_length': -1}):
            profile = profile_from_ollama({'model_info': meta})
            self.assertIsNone(profile['model_context_length'])
            self.assertNotIn('num_ctx', ollama_selection_values(profile))

    def test_unknown_is_not_unsupported(self):
        self.assertEqual(profile_from_ollama({})['restrictions'], {})

    def test_capability_restrictions(self):
        profile = profile_from_ollama({'capabilities': ['completion']})
        self.assertEqual(profile['restrictions']['think']['mode'], 'omit')
        self.assertEqual(profile['restrictions']['function_calling']['value'], 'legacy')
        payload = {'think': True, 'options': {'think': True, 'temperature': 0.2}}
        enforce_ollama_payload(payload, profile)
        self.assertEqual(payload, {'options': {'temperature': 0.2}})

    def test_thinking_modes(self):
        profile = profile_from_ollama({'thinking': {'values': ['low', 'high'], 'default': 'low'}})
        payload = {'think': True}
        enforce_ollama_payload(payload, profile)
        self.assertEqual(payload, {})
        payload = {'think': 'high'}
        enforce_ollama_payload(payload, profile)
        self.assertEqual(payload, {'think': 'high'})

    def test_recover_only_explicit_rejections(self):
        self.assertEqual(classify_ollama_error(400, 'model does not support thinking', {'think': True}), 'thinking')
        self.assertEqual(classify_ollama_error(400, 'model does not support tools', {'tools': [{}]}), 'native_tools')
        self.assertIsNone(classify_ollama_error(401, 'model does not support thinking', {'think': True}))
        self.assertIsNone(classify_ollama_error(400, 'model does not support thinking', {}))
        self.assertIsNone(classify_ollama_error(500, 'model does not support tools', {'tools': [{}]}))

    def test_learned_restrictions_and_revision_identity(self):
        profile = profile_from_ollama({})
        record_restriction(profile, 'thinking')
        self.assertEqual(profile['restrictions']['think']['source'], 'Ollama capability error')
        self.assertNotEqual(profile_cache_key('server1', 'model', 'v1'), profile_cache_key('server1', 'model', 'v2'))
        self.assertNotEqual(profile_cache_key('server1', 'model', 'v1'), profile_cache_key('server2', 'model', 'v1'))

    def test_malformed_parameters(self):
        self.assertEqual(parse_ollama_parameters({'temperature': 1}), {})
        self.assertEqual(parse_ollama_parameters('temperature\nseed 0'), {'seed': 0})


if __name__ == '__main__':
    unittest.main()
