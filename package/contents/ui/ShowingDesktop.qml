// Kept in its own file and loaded with a Loader: if this import isn't
// available on some system, only Show Desktop detection is lost.
import QtQuick
import org.kde.kwindowsystem

Item {
    readonly property bool showing: KWindowSystem.showingDesktop
}
