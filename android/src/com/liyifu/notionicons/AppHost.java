package com.liyifu.notionicons;

import android.app.Activity;
import android.view.View;
import java.io.File;

/**
 * Shared coordinator interface between MainActivity and the 4 tab views.
 */
public interface AppHost {
    int TAB_HOME = 0;
    int TAB_ICONS = 1;
    int TAB_SHAPE = 2;
    int TAB_REQUEST = 3;

    interface TabPage {
        View getView();
        void onShow();
        void refreshStrings();
        void onShapeChanged(String newShape);
    }

    Activity getActivity();
    IconBitmapEngine getBitmapEngine();
    PackIndex getPackIndex();
    UpdateChecker getUpdateChecker();

    String getPreviewShape();
    void setPreviewShape(String shape);

    boolean isPickerMode();
    void deliverPickedIcon(String drawableName, String shape);

    void switchToTab(int tabIndex);
    void openUrl(String url);
    boolean isThemeParkInstalled();
    void openThemePark();
    void installDownloadedApk(File apkFile);
}
