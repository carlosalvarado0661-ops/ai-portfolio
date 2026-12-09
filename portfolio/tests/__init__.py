"""Test package setup.

Uploaded files go to a throw-away folder during tests, so running the seed command
(which copies the cover screenshots) or uploading test images never touches media/.
"""

import atexit
import shutil
import tempfile

from django.test.utils import override_settings

_TEST_MEDIA_ROOT = tempfile.mkdtemp(prefix='portfolio-test-media-')
override_settings(MEDIA_ROOT=_TEST_MEDIA_ROOT).enable()
atexit.register(shutil.rmtree, _TEST_MEDIA_ROOT, ignore_errors=True)
