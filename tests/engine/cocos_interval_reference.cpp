// Compile against an independently supplied Cocos2d-x 3.17.2 Windows host.
// No source games, assets, display window or engine implementation is bundled.
#include "cocos2d.h"
#include <fstream>
#include <iomanip>
using namespace cocos2d;

class IntervalProbeApp : public Application {
public:
    bool applicationDidFinishLaunching() override { return true; }
    void applicationDidEnterBackground() override {}
    void applicationWillEnterForeground() override {}
};

int WINAPI WinMain(HINSTANCE, HINSTANCE, LPSTR, int) {
    IntervalProbeApp app;
    const std::string version = cocos2dVersion();
    if (COCOS2D_VERSION != 0x00031702 || version != "cocos2d-x-3.17.2") return 2;
    std::ofstream output("interval-reference.json");
    output << std::setprecision(12) << "{\"source_version\":\"" << version.substr(10) << "\",\"cases\":[";
    const float durations[] = {0.f, .016f, .07f, .4f};
    const float deltas[] = {0.f, 1.f/60.f, 1.f/30.f, .01f, .25f, .25f};
    for (int c = 0; c < 4; ++c) {
        if (c) output << ',';
        auto node = Node::create();
        auto action = MoveTo::create(durations[c], Vec2(0, 1));
        action->startWithTarget(node);
        output << "{\"duration\":" << durations[c] << ",\"steps\":[";
        for (int i = 0; i < 6; ++i) {
            if (i) output << ',';
            action->step(deltas[i]);
            output << "{\"delta\":" << deltas[i]
                << ",\"elapsed\":" << action->getElapsed()
                << ",\"progress\":" << node->getPositionY()
                << ",\"done\":" << (action->isDone() ? "true" : "false") << '}';
        }
        action->stop();
        output << "]}";
    }
    output << "]}";
    return 0;
}
