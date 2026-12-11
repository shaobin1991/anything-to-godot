// Standalone host for extracted, unchanged official scene methods.
// Source methods and license are copied by make_official_physics_host.py.
#include "cocos2d.h"
#include <cstdlib>
#include <fstream>
#include <unordered_map>
USING_NS_CC;

struct VisibleRect {
    static Vec2 leftBottom() { return Vec2(0, 0); }
    static Vec2 rightBottom() { return Vec2(960, 0); }
    static Vec2 center() { return Vec2(480, 320); }
};
constexpr int DRAG_BODYS_TAG = 0x80;

class PhysicsDemo : public Scene {
public:
    bool init() override { return initWithPhysics(); }
    void onEnter() override {
        Scene::onEnter();
        auto title = Label::createWithSystemFont("One Way Platform", "Arial", 26);
        title->setPosition(480, 610);
        addChild(title);
        MenuItemFont::setFontSize(18);
        auto toggle = MenuItemFont::create("Toggle debug", [this](Ref*) {
            debug = !debug;
            _physicsWorld->setDebugDrawMask(debug ? PhysicsWorld::DEBUGDRAW_ALL : PhysicsWorld::DEBUGDRAW_NONE);
        });
        auto menu = Menu::create(toggle, nullptr);
        menu->setPosition(960 - toggle->getContentSize().width / 2 - 10, 640 - toggle->getContentSize().height / 2 - 10);
        addChild(menu);
    }
    Sprite* makeBox(Vec2 point, Size size, int color = 0, PhysicsMaterial material = PHYSICSBODY_MATERIAL_DEFAULT);
    Sprite* makeBall(Vec2 point, float radius, PhysicsMaterial material = PHYSICSBODY_MATERIAL_DEFAULT);
    bool onTouchBegan(Touch*, Event*);
    void onTouchMoved(Touch*, Event*);
    void onTouchEnded(Touch*, Event*);
    SpriteBatchNode* _ball = nullptr;
    std::unordered_map<int, Node*> _mouses;
    bool debug = false;
};

class PhysicsDemoOneWayPlatform : public PhysicsDemo {
public:
    CREATE_FUNC(PhysicsDemoOneWayPlatform);
    void onEnter() override;
    bool onContactBegin(PhysicsContact& contact);
    std::string title() const;
};

#include "official_methods.inc"

class PhysicsApp : public Application {
public:
    bool applicationDidFinishLaunching() override {
        auto director = Director::getInstance();
        auto view = GLViewImpl::createWithRect("Cocos2d-x original physics", Rect(0, 0, 960, 640));
        director->setOpenGLView(view);
        view->setDesignResolutionSize(960, 640, ResolutionPolicy::EXACT_FIT);
        director->setAnimationInterval(1.0 / 60.0);
        char executable[MAX_PATH];
        GetModuleFileNameA(nullptr, executable, MAX_PATH);
        std::string binary = executable;
        const auto resources = binary.substr(0, binary.find_last_of("\\/")) + "/../source";
        FileUtils::getInstance()->addSearchPath(resources);
        for (auto asset : {"Images/ball.png", "Images/YellowSquare.png", "Images/CyanSquare.png"}) {
            if (FileUtils::getInstance()->fullPathForFilename(asset).empty()) return false;
        }
        std::srand(1);
        scene = PhysicsDemoOneWayPlatform::create();
        director->runWithScene(scene);
        const char* output = std::getenv("ANYTHING_TO_GODOT_ARTIFACTS");
        if (output) {
            directory = output;
            director->getScheduler()->schedule([this](float) { validate(); }, this, 0, false, "physics-validation");
        }
        return true;
    }
    void applicationDidEnterBackground() override { Director::getInstance()->stopAnimation(); }
    void applicationWillEnterForeground() override { Director::getInstance()->startAnimation(); }
private:
    PhysicsDemoOneWayPlatform* scene = nullptr;
    Node* ball = nullptr;
    std::string directory;
    std::ofstream trajectory;
    int frame = -1;
    bool capturePending = false;
    void validate() {
        if (capturePending) return;
        if (frame < 0) {
            scene->getPhysicsWorld()->setAutoStep(false);
            for (auto child : scene->getChildren())
                if (child->getPhysicsBody() && child->getPhysicsBody()->getTag() == DRAG_BODYS_TAG) ball = child;
            if (!ball) { Director::getInstance()->end(); return; }
            // Reset after the first rendered frame so both traces start at the authored state.
            ball->setPosition(480, 270);
            ball->getPhysicsBody()->setVelocity(Vec2(0, 150));
            trajectory.open(directory + "/cocos-trajectory.csv");
            trajectory << "frame,x,y,vx,vy\n";
            std::ofstream metadata(directory + "/cocos-physics-settings.json");
            metadata << "{\"mass\":" << ball->getPhysicsBody()->getMass()
                     << ",\"moment\":" << ball->getPhysicsBody()->getMoment()
                     << ",\"gravity_y\":" << scene->getPhysicsWorld()->getGravity().y
                     << ",\"step\":0.016666666666666666,\"viewport\":[960,640]}";
            frame = 0;
        }
        auto position = ball->getPosition();
        auto velocity = ball->getPhysicsBody()->getVelocity();
        trajectory << frame << ',' << position.x << ',' << 640 - position.y << ',' << velocity.x << ',' << -velocity.y << '\n';
        if (frame == 0 || frame == 90 || frame == 240) {
            capturePending = true;
            utils::captureScreen([this](bool captured, const std::string&) {
                capturePending = false;
                if (!captured) { Director::getInstance()->end(); return; }
                advance();
            }, directory + "/cocos-" + std::to_string(frame) + ".png");
            return;
        }
        advance();
    }
    void advance() {
        if (++frame == 301) {
            Touch touch;
            auto point = Director::getInstance()->convertToUI(ball->getPosition());
            touch.setTouchInfo(1, point.x, point.y);
            bool began = scene->onTouchBegan(&touch, nullptr);
            std::ofstream dragReport(directory + "/cocos-drag.json");
            dragReport << "{\"began\":" << (began ? "true" : "false")
                       << ",\"touch_x\":" << touch.getLocation().x << ",\"touch_y\":" << touch.getLocation().y
                       << ",\"ball_x\":" << ball->getPosition().x << ",\"ball_y\":" << ball->getPosition().y;
            dragReport << "}";
        }
        if (frame == 302) {
            // Match separate pointer-down/move frames: source joints initialize on the next step.
            Touch touch;
            auto point = Director::getInstance()->convertToUI(Vec2(600, 410));
            touch.setTouchInfo(1, point.x, point.y);
            scene->onTouchMoved(&touch, nullptr);
        }
        if (frame == 331) {
            Touch touch;
            touch.setTouchInfo(1, 600, 230);
            scene->onTouchEnded(&touch, nullptr);
        }
        if (frame > 360) {
            trajectory.close();
            Director::getInstance()->getScheduler()->schedule([](float) { Director::getInstance()->end(); }, this, 0, 0, 0.2f, false, "finish");
            Director::getInstance()->getScheduler()->unschedule("physics-validation", this);
            return;
        }
        scene->getPhysicsWorld()->step(1.0f / 60.0f);
    }
};

int WINAPI WinMain(HINSTANCE, HINSTANCE, LPSTR, int) {
    PhysicsApp app;
    return Application::getInstance()->run();
}
