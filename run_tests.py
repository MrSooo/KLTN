import unittest
import sys

loader = unittest.TestLoader()
suite = loader.discover('tests', pattern='test_baselines.py')
runner = unittest.TextTestRunner(verbosity=1)
result = runner.run(suite)

print(f'\n\n=== SUMMARY ===')
print(f'Tests run: {result.testsRun}')
print(f'Failures: {len(result.failures)}')
print(f'Errors: {len(result.errors)}')
print(f'Status: {"PASSED" if result.wasSuccessful() else "FAILED"}')

sys.exit(0 if result.wasSuccessful() else 1)
