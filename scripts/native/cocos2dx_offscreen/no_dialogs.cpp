#include "platform/CCCommon.h"
#include <cstdio>
#include <stdexcept>
#include <string>

namespace cocos2d {
// The desktop SDK opens native dialogs on GL failures, even with a hidden view.
void MessageBox(const char* message, const char* title) {
    throw std::runtime_error(std::string("Suppressed native dialog: ")
        + (title ? title : "") + ": " + (message ? message : ""));
}
void LuaLog(const char* message) {
    std::fprintf(stderr, "%s\n", message ? message : "");
}
}
