# -*- coding: utf-8 -*-
#
# MusicBrainz Picard Plugin: Load Raw LRC Lyrics
#

PLUGIN_NAME = ".lrc importer"
PLUGIN_AUTHOR = "mbsoft"
PLUGIN_DESCRIPTION = "Loads and embeds lyrics from the .lrc file with the same filename into the Lyrics tag without any modifications, then deletes the .lrc file after saving."
PLUGIN_VERSION = "1.1"
PLUGIN_API_VERSIONS = ["2.0", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "3.0"]
PLUGIN_LICENSE = "GPL-2.0-or-later"
PLUGIN_LICENSE_URL = "https://www.gnu.org/licenses/gpl-2.0.html  "

from picard import log
from picard.file import File
import os

class LRCPlugin:
    def __init__(self):
        try:
            from picard.file import register_file_post_load_processor, register_file_post_save_processor
            register_file_post_load_processor(self.load_lrc_file)
            register_file_post_save_processor(self.delete_lrc_file)
        except ImportError as e:
            log.error(f".lrc importer: Could not register processors: {e}")

    def load_lrc_file(self, file):
        try:
            audio_path = file.filename
            lrc_path = os.path.splitext(audio_path)[0] + ".lrc"

            if os.path.isfile(lrc_path):
                content = ""
                try:
                    with open(lrc_path, 'r', encoding='utf-8-sig') as f:
                        content = f.read()
                except UnicodeDecodeError:
                    with open(lrc_path, 'r', encoding='latin-1') as f:
                        content = f.read()
                    log.warning(f".lrc importer: {lrc_path} was not UTF-8, fallback to latin-1")

                if content:
                    file.metadata['lyrics'] = content
                    file._lrc_path_to_delete = lrc_path
                    log.info(f".lrc importer: Loaded lyrics from {lrc_path}")
                else:
                    log.warning(f".lrc importer: {lrc_path} was empty")
        except Exception as e:
            log.error(f".lrc importer: Error loading LRC file: {e}")

    def delete_lrc_file(self, file):
        try:
            lrc_path = getattr(file, '_lrc_path_to_delete', None)
            
            if lrc_path and os.path.isfile(lrc_path):
                os.remove(lrc_path)
                log.info(f".lrc importer: Deleted LRC file {lrc_path}")
                delattr(file, '_lrc_path_to_delete')
            elif lrc_path:
                log.warning(f".lrc importer: LRC file {lrc_path} not found at save time")
        except Exception as e:
            log.error(f".lrc importer: Error deleting LRC file: {e}")

try:
    plugin = LRCPlugin()
except Exception as e:
    log.error(f".lrc importer: Failed to initialize: {e}")
