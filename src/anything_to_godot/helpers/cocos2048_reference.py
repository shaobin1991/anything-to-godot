"""Extract the pinned upstream move functions, unchanged, into a C++ logic oracle.

Build the printed output with a C++17 compiler. This is not a Cocos renderer.
"""

from pathlib import Path


def function(text: str, signature: str) -> str:
    start = text.index(signature)
    opening = text.index("{", start)
    depth = 1
    end = opening + 1
    while depth:
        depth += (text[end] == "{") - (text[end] == "}")
        end += 1
    return text[start:end]


def write_reference(source_directory: Path, output: Path) -> Path:
    source = (source_directory / "Classes/GameScene.cpp").read_text(encoding="utf-8")
    functions = "\n".join(function(source, f"bool GameScene::do{direction}()") for direction in ["Up", "Down", "Left", "Right"])
    # Reuse the original game's terminal-state predicate without its engine side effects.
    check = function(source, "void GameScene::checkGameOver()")
    predicate = check[check.index("    bool isGameOver"):check.index("    if (isGameOver)")]
    harness = r'''
#include <iostream>
struct Card {
    int value = 0;
    int getNumber() { return value; }
    void setNumber(int number) { value = number; }
};
struct GameScene {
    Card storage[4][4];
    Card *table[4][4];
    int score = 0;
    GameScene() { for(int r=0;r<4;r++) for(int c=0;c<4;c++) table[r][c]=&storage[r][c]; }
    void playCombinedEffect() {}
    void flushScoreBoard(int value) { score += value; }
    bool doUp(); bool doDown(); bool doLeft(); bool doRight();
    bool over();
};
'''
    harness += functions + "\nbool GameScene::over() {\n" + predicate + "\nreturn isGameOver;\n}\n"
    harness += r'''
int main() {
    int direction;
    while (std::cin >> direction) {
        GameScene game;
        for (int r=0;r<4;r++) for(int c=0;c<4;c++) std::cin >> game.storage[r][c].value;
        bool changed = direction==0 ? game.doLeft() : direction==1 ? game.doRight() : direction==2 ? game.doUp() : game.doDown();
        std::cout << changed << " " << game.score << " " << game.over();
        for (int r=0;r<4;r++) for(int c=0;c<4;c++) std::cout << " " << game.storage[r][c].value;
        std::cout << "\n";
    }
}
'''
    output.write_text("/* See SOURCE_LICENSE.txt (upstream MIT). */\n" + harness, encoding="utf-8")
    (output.parent / "SOURCE_LICENSE.txt").write_bytes((source_directory / "LICENSE").read_bytes())
    return output
