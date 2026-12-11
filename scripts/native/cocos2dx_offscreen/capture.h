#pragma once
#include "cocos2d.h"
#include "external/glfw3/include/win32/glfw3.h"
#include <algorithm>
#include <exception>
#include <stdexcept>
#include <vector>

namespace migration_capture {
inline void require_hidden(cocos2d::GLViewImpl* view) {
    if (!view || !view->getWindow()
            || glfwGetWindowAttrib(view->getWindow(), GLFW_VISIBLE)
            || glfwGetWindowAttrib(view->getWindow(), GLFW_FOCUSED))
        throw std::runtime_error("Expected an invisible, unfocused Cocos view");
}

inline cocos2d::GLViewImpl* create_view(int width, int height) {
    if (!glfwInit()) throw std::runtime_error("GLFW initialization failed");
    glfwWindowHint(GLFW_VISIBLE, GLFW_FALSE);
    GLContextAttrs attributes = {8, 8, 8, 8, 24, 8};
    cocos2d::GLView::setGLContextAttrs(attributes);
    auto* view = cocos2d::GLViewImpl::createWithRect(
        "Source offscreen validation", cocos2d::Rect(0, 0, width, height));
    require_hidden(view);
    cocos2d::Director::getInstance()->setOpenGLView(view);
    return view;
}

inline void capture_frame(cocos2d::Director* director, cocos2d::GLViewImpl* view,
                          int width, int height, const std::vector<std::string>& paths) {
    bool captured = false;
    std::exception_ptr failure;
    // Read the actual camera-rendered frame before swapBuffers. Re-visiting the
    // scene bypasses camera masks and can lose stencil clipping or scene changes.
    auto* listener = director->getEventDispatcher()->addCustomEventListener(
        cocos2d::Director::EVENT_AFTER_DRAW, [&](cocos2d::EventCustom*) {
        try {
            require_hidden(view);
            if (!director->getRunningScene()) throw std::runtime_error("No running scene to capture");
            int actual_width = 0, actual_height = 0;
            glfwGetFramebufferSize(view->getWindow(), &actual_width, &actual_height);
            GLint stencil_bits = 0, framebuffer = -1;
            glGetIntegerv(GL_STENCIL_BITS, &stencil_bits);
            glGetIntegerv(GL_FRAMEBUFFER_BINDING, &framebuffer);
            if (actual_width != width || actual_height != height || stencil_bits < 8 || framebuffer != 0)
                throw std::runtime_error("Expected matching default framebuffer with stencil attachment");
            std::vector<unsigned char> pixels(width * height * 4);
            glReadPixels(0, 0, width, height, GL_RGBA, GL_UNSIGNED_BYTE, pixels.data());
            if (glGetError() != GL_NO_ERROR) throw std::runtime_error("Framebuffer read failed");
            const size_t row = width * 4;
            for (int y = 0; y < height / 2; ++y)
                std::swap_ranges(pixels.begin() + y * row, pixels.begin() + (y + 1) * row,
                                 pixels.begin() + (height - y - 1) * row);
            cocos2d::Image image;
            if (!image.initWithRawData(pixels.data(), pixels.size(), width, height, 8, false))
                throw std::runtime_error("Framebuffer image creation failed");
            for (const auto& path : paths)
                if (!image.saveToFile(path, false)) throw std::runtime_error("Offscreen PNG write failed");
            captured = true;
        } catch (...) { failure = std::current_exception(); }
    });
    director->mainLoop();
    director->getEventDispatcher()->removeEventListener(listener);
    if (failure) std::rethrow_exception(failure);
    if (!captured) throw std::runtime_error("Director did not render a frame");
}
}
