#!/usr/bin/env bash
set -eu
test -f /tmp_workspace/task.json
test -f /tmp_workspace/metadata.json
test -f /tmp_workspace/IPF-X_image.png
test -f /tmp_workspace/IPF-Y_image.png
test -f /tmp_workspace/IPF-Z_image.png
test -f /tmp_workspace/IPF-X_color_key.png
test -f /tmp_workspace/IPF-Y_color_key.png
test -f /tmp_workspace/IPF-Z_color_key.png
