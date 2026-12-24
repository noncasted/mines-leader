mergeInto(LibraryManager.library,
    {
        WebLobbyGetUrl: function () {
            const href = window.location.href || '';
            const size = lengthBytesUTF8(href) + 1;
            const buffer = _malloc(size);
            stringToUTF8(href, buffer, size);
            return buffer;
        },

        WebLobbyClearParam: function () {
            try {
                const url = new URL(window.location.href);

                if (url.searchParams.has('lobby') === false)
                    return;

                url.searchParams.delete('lobby');
                window.history.replaceState(null, '', url.toString());
            } catch (e) {
                console.error('[LobbyUrl] Failed to clear lobby param: ' + e);
            }
        }
    });
