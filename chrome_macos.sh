#!/bin/sh
# Chrome's background updater keeps the output open, so the test hangs on browser close
# Фоновое обновление Chrome держит вывод открытым, и тест зависает при закрытии браузера
exec "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "$@" >/dev/null 2>&1
