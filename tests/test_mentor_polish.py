import unittest
from unittest.mock import Mock
from aegis.ollama import payload, OllamaClient, OllamaError

class MentorPolish(unittest.TestCase):
    def test_context_budget_preserves_latest(self):
        messages=[{'role':'user','content':'old '*3000},{'role':'assistant','content':'old answer'},{'role':'user','content':'Explain DNS'}]
        result=payload('mock:local','Learning',messages,True)
        self.assertEqual(result['messages'][-1]['content'],'Explain DNS')
        self.assertLessEqual(sum(len(m['content']) for m in result['messages'][1:]),8000)
        self.assertEqual(result['keep_alive'],'5m')
    def test_warm_only_installed(self):
        c=OllamaClient();c.models=Mock(return_value=['mock:local']);c._json=Mock(return_value={})
        c.warm('mock:local');c._json.assert_called_once_with('/api/generate',{'model':'mock:local','prompt':'','stream':False,'keep_alive':'5m'})
        with self.assertRaises(OllamaError):c.warm('missing:local')
