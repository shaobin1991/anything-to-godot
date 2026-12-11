#pragma once
#include "cocos2d.h"

// Original synthetic fixture: camera masks, stencil clipping and scene lifetime.
class RegressionScene {
    static cocos2d::Scene* frame(const cocos2d::Color4F& color) {
        auto* scene = cocos2d::Scene::create();
        auto* marker = cocos2d::DrawNode::create();
        marker->drawSolidRect({10, 10}, {30, 30}, color);
        scene->addChild(marker);
        auto* hidden = cocos2d::DrawNode::create();
        hidden->drawSolidRect({60, 10}, {80, 30}, cocos2d::Color4F::BLUE);
        hidden->setCameraMask(0);
        scene->addChild(hidden);
        auto* stencil = cocos2d::DrawNode::create();
        stencil->drawSolidRect({100, 10}, {120, 30}, cocos2d::Color4F::WHITE);
        auto* clip = cocos2d::ClippingNode::create(stencil);
        auto* content = cocos2d::DrawNode::create();
        content->drawSolidRect({100, 10}, {140, 30}, cocos2d::Color4F::GREEN);
        clip->addChild(content);
        scene->addChild(clip);
        return scene;
    }
public:
    static cocos2d::Scene* createScene() {
        auto* scene = frame(cocos2d::Color4F::RED);
        scene->schedule([](float) {
            static int updates = 0;
            if (++updates == 2)
                cocos2d::Director::getInstance()->replaceScene(frame(cocos2d::Color4F::YELLOW));
        }, "replace");
        return scene;
    }
};
