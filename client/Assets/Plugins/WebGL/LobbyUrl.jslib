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
        },

        // Starts an async browser clipboard read from a user click gesture (Paste button).
        // State: 0 = idle/pending, 1 = success (text ready), -1 = denied/unavailable.
        WebLobbyRequestClipboardRead: function () {
            window.webLobbyClipRead = { state: 0, text: null };

            if (navigator.clipboard === undefined || typeof navigator.clipboard.readText !== 'function') {
                window.webLobbyClipRead.state = -1;
                return;
            }

            navigator.clipboard.readText().then(function (text) {
                window.webLobbyClipRead.text = text || '';
                window.webLobbyClipRead.state = 1;
            }).catch(function () {
                window.webLobbyClipRead.state = -1;
            });
        },

        WebLobbyGetClipboardReadState: function () {
            if (window.webLobbyClipRead === undefined)
                return -1;

            return window.webLobbyClipRead.state;
        },

        WebLobbyTakeClipboardReadText: function () {
            if (window.webLobbyClipRead === undefined || window.webLobbyClipRead.text === null)
                return null;

            const text = window.webLobbyClipRead.text;
            window.webLobbyClipRead = { state: 0, text: null };
            const size = lengthBytesUTF8(text) + 1;
            const buffer = _malloc(size);
            stringToUTF8(text, buffer, size);
            return buffer;
        }
    });
