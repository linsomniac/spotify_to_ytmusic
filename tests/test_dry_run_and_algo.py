#!/usr/bin/env python

"""Tests for the --algo pass-through and for --dry-run not modifying YouTube Music."""

import sys
import unittest
from unittest.mock import patch, MagicMock

from spotify2ytmusic import backend, cli


class TestAlgoPassThrough(unittest.TestCase):
    """--algo must reach the backend instead of being silently ignored."""

    @patch("spotify2ytmusic.cli.backend.copy_playlist")
    def test_copy_playlist_passes_algo(self, mock_copy):
        with patch.object(sys, "argv", ["copy_playlist", "--algo", "1", "SRC", "DST"]):
            cli.copy_playlist()
        self.assertEqual(mock_copy.call_args.kwargs["yt_search_algo"], 1)

    @patch("spotify2ytmusic.cli.backend.copy_all_playlists")
    def test_copy_all_playlists_passes_algo(self, mock_copy):
        with patch.object(sys, "argv", ["copy_all_playlists", "--algo", "2"]):
            cli.copy_all_playlists()
        self.assertEqual(mock_copy.call_args.kwargs["yt_search_algo"], 2)

    @patch("spotify2ytmusic.cli.backend.copy_playlist")
    def test_algo_defaults_to_zero(self, mock_copy):
        with patch.object(sys, "argv", ["copy_playlist", "SRC", "DST"]):
            cli.copy_playlist()
        self.assertEqual(mock_copy.call_args.kwargs["yt_search_algo"], 0)


class TestDryRunCreatesNothing(unittest.TestCase):
    """A dry run must not create playlists (or change anything on YouTube Music)."""

    @patch("spotify2ytmusic.backend.copier")
    @patch("spotify2ytmusic.backend._ytmusic_create_playlist")
    @patch("spotify2ytmusic.backend.get_playlist_id_by_name", return_value=None)
    @patch("spotify2ytmusic.backend.get_ytmusic")
    def test_copy_playlist_dry_run_does_not_create(
        self, _yt, _lookup, mock_create, _copier
    ):
        backend.copy_playlist("SRC", "+New Playlist", dry_run=True)
        mock_create.assert_not_called()

    @patch("spotify2ytmusic.backend.copier")
    @patch("spotify2ytmusic.backend._ytmusic_create_playlist", return_value="PLnew")
    @patch("spotify2ytmusic.backend.get_playlist_id_by_name", return_value=None)
    @patch("spotify2ytmusic.backend.get_ytmusic")
    def test_copy_playlist_real_run_still_creates(
        self, _yt, _lookup, mock_create, _copier
    ):
        backend.copy_playlist("SRC", "+New Playlist", dry_run=False)
        mock_create.assert_called_once()

    @patch("spotify2ytmusic.backend.iter_spotify_playlist")
    @patch("spotify2ytmusic.backend.copier")
    @patch("spotify2ytmusic.backend._ytmusic_create_playlist")
    @patch("spotify2ytmusic.backend.get_playlist_id_by_name", return_value=None)
    @patch("spotify2ytmusic.backend.get_ytmusic")
    @patch("spotify2ytmusic.backend.load_playlists_json")
    def test_copy_all_playlists_dry_run_does_not_create(
        self, mock_load, _yt, _lookup, mock_create, _copier, _iter
    ):
        mock_load.return_value = {"playlists": [{"id": "p1", "name": "One", "tracks": []}]}
        backend.copy_all_playlists(dry_run=True)
        mock_create.assert_not_called()


if __name__ == "__main__":
    unittest.main()
