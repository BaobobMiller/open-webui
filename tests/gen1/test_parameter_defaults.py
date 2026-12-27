import unittest

from open_webui.utils.misc import resolve_inherited_model_params, resolve_model_file_defaults, resolve_workspace_model_params
from open_webui.utils.payload import (
    apply_chat_model_params,
    apply_model_params_to_body_ollama,
    apply_params_to_form_data,
    convert_chat_completions_payload_to_ollama,
)


class ParameterDefaultTests(unittest.TestCase):
    def test_request_overrides_saved_model_and_null_inherits(self):
        form = {'stream': True, 'params': {
            'stream_response': False, 'function_calling': 'legacy',
            'stream_delta_chunk_size': 2, 'reasoning_tags': False,
            'compact_token_threshold': 1000, 'temperature': None,
            'custom_params': {'seed': None, 'num_ctx': 4096},
        }}
        preset = {'stream_response': True, 'function_calling': 'native',
                  'stream_delta_chunk_size': 4, 'reasoning_tags': True,
                  'compact_token_threshold': 80000, 'temperature': 0.4,
                  'custom_params': {'seed': 0}}
        settings = apply_chat_model_params(form, preset, {}, {})
        self.assertFalse(form['stream'])
        self.assertEqual(settings, {'function_calling': 'legacy',
                                    'stream_delta_chunk_size': 2,
                                    'reasoning_tags': False,
                                    'compact_token_threshold': 1000})
        self.assertEqual(form['params']['temperature'], 0.4)
        self.assertEqual(form['params']['custom_params'], {'seed': 0, 'num_ctx': 4096})

    def test_custom_parameter_null_inherits_at_each_model_level(self):
        result = resolve_inherited_model_params(
            {'custom_params': {'seed': 0}},
            {'custom_params': {'seed': None, 'num_ctx': 4096}},
            {'custom_params': {'num_ctx': None}},
        )
        self.assertEqual(result['custom_params'], {'seed': 0, 'num_ctx': 4096})

    def test_model_file_source_is_live_and_falls_back_to_admin(self):
        defaults = {'num_ctx': 16384, 'temperature': 0.4, 'custom_params': {'seed': 9}}
        base = {'model_file_params': ['num_ctx', 'custom_params.seed']}
        self.assertEqual(resolve_model_file_defaults(defaults, base, {'num_ctx': 40960, 'seed': 0}),
                         {'num_ctx': 40960, 'temperature': 0.4, 'custom_params': {'seed': 0}})
        self.assertEqual(resolve_model_file_defaults(defaults, base, {}),
                         defaults)

    def test_workspace_inherits_selected_source_but_cannot_change_it(self):
        base = {'model_file_params': ['num_ctx', 'temperature']}
        workspace = {'num_ctx': 8192, 'model_file_params': ['top_p']}
        merged = resolve_workspace_model_params(base, workspace)
        result = resolve_model_file_defaults({'num_ctx': 16384, 'temperature': 0.4, 'top_p': 0.7},
                                             merged, {'num_ctx': 40960, 'temperature': 0.8, 'top_p': 0.9})
        self.assertEqual(result, {'num_ctx': 8192, 'temperature': 0.8, 'top_p': 0.7})

    def test_source_selection_never_reaches_provider(self):
        form = {'params': {'model_file_params': ['num_ctx'], 'custom_params': {'model_file_params': ['temperature']}}}
        apply_params_to_form_data(form, {'owned_by': 'ollama'})
        self.assertNotIn('options', form)

    def test_unmodified_parameters_are_not_sent(self):
        form = {'model': 'example', 'messages': [], 'params': {
            'temperature': None, 'think': None, 'keep_alive': None,
            'custom_params': {'num_ctx': None},
        }}
        apply_params_to_form_data(form, {'owned_by': 'ollama'})
        self.assertNotIn('options', form)
        payload = convert_chat_completions_payload_to_ollama(form)
        apply_model_params_to_body_ollama({'temperature': None, 'think': None}, payload)
        self.assertNotIn('options', payload)
        self.assertNotIn('think', payload)
        self.assertNotIn('keep_alive', payload)

    def test_explicit_root_and_generation_values_survive_router(self):
        form = {'model': 'example', 'messages': [], 'params': {
            'think': False, 'keep_alive': '12h', 'temperature': 0,
            'format': 'json', 'stop': [],
        }}
        apply_params_to_form_data(form, {'owned_by': 'ollama'})
        payload = convert_chat_completions_payload_to_ollama(form)
        apply_model_params_to_body_ollama({
            'think': True, 'keep_alive': '5m', 'temperature': 0.8,
            'format': {'type': 'object'}, 'stop': ['old'],
        }, payload)
        self.assertIs(payload['think'], False)
        self.assertEqual(payload['keep_alive'], '12h')
        self.assertEqual(payload['format'], 'json')
        self.assertEqual(payload['options'], {'temperature': 0, 'stop': []})

    def test_null_explicit_options_do_not_erase_configured_values(self):
        form = {'params': {'temperature': 0.4}, 'options': {'temperature': None}}
        apply_params_to_form_data(form, {'owned_by': 'ollama'})
        self.assertEqual(form['options'], {'temperature': 0.4})


if __name__ == '__main__':
    unittest.main()
