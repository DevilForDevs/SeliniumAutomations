if __package__:
    from .downloader_app import DownloaderApp, launch_gui, main
    from .endpoints.config import (
        BASE_DIR,
        CLIENT_CAPABILITIES,
        DATA_DIR,
        DRM_PARAMETERS,
        EPISODES_JSON,
        MAX_WORKERS,
        OUTPUT_DIR,
        PARAMS,
        PARENT_DIR,
        TOKEN_FILE,
        USER_AGENT,
        build_headers,
        load_inputs,
    )
    from .endpoints.media import download_episode, download_stream
    from .utils.paths import (
        episode_output_path,
        season_output_dir,
        txt2filename,
    )
    from .endpoints.streams import (
        open_stream_url,
        resolve_episode_stream_url,
    )
    from .seasonsExtractor import (
        load_episodes as fetch_season_episodes,
        parse_show_url,
    )
else:
    from downloader_app import DownloaderApp, launch_gui, main
    from endpoints.config import (
        BASE_DIR,
        CLIENT_CAPABILITIES,
        DATA_DIR,
        DRM_PARAMETERS,
        EPISODES_JSON,
        MAX_WORKERS,
        OUTPUT_DIR,
        PARAMS,
        PARENT_DIR,
        TOKEN_FILE,
        USER_AGENT,
        build_headers,
        load_inputs,
    )
    from endpoints.media import download_episode, download_stream
    from utils.paths import episode_output_path, season_output_dir, txt2filename
    from endpoints.streams import (
        open_stream_url,
        resolve_episode_stream_url,
    )
    from seasonsExtractor import load_episodes as fetch_season_episodes, parse_show_url

__all__ = [
    "BASE_DIR",
    "CLIENT_CAPABILITIES",
    "DATA_DIR",
    "DRM_PARAMETERS",
    "DownloaderApp",
    "EPISODES_JSON",
    "MAX_WORKERS",
    "OUTPUT_DIR",
    "PARAMS",
    "PARENT_DIR",
    "TOKEN_FILE",
    "USER_AGENT",
    "build_headers",
    "download_episode",
    "download_stream",
    "episode_output_path",
    "fetch_season_episodes",
    "launch_gui",
    "load_inputs",
    "main",
    "open_stream_url",
    "parse_show_url",
    "resolve_episode_stream_url",
    "season_output_dir",
    "txt2filename",
]


if __name__ == "__main__":
    main()
