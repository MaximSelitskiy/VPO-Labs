#pragma once

#include "../IEditorAction.h"
#include "../../../core/interfaces/ILogger.h"

#include <ftxui/component/screen_interactive.hpp>
#include <ftxui/component/component.hpp>
#include <ftxui/dom/elements.hpp>
#include <string>
#include <vector>
#include <numeric>
#include <stdexcept>

namespace Engine::Adapters::Editor::Actions
{

    class ResizeMapAction : public IEditorAction
    {
    public:
        ResizeMapAction(std::shared_ptr<Core::Interfaces::ILogger> logger) : IEditorAction(std::move(logger)) {}

        ~ResizeMapAction() override = default;

        ResizeMapAction(const ResizeMapAction &) = delete;

        ResizeMapAction &operator=(const ResizeMapAction &) = delete;

        ResizeMapAction(ResizeMapAction &&other) noexcept = default;

        ResizeMapAction &operator=(ResizeMapAction &&other) noexcept = default;

        void execute(EditorState &editor_state) override
        {
            using namespace ftxui;

            auto &project = editor_state.getEditorProject();
            auto &current_map = project.getMap();
            Core::Models::Vec2 current_size = current_map.getSize();

            std::string w_str = std::to_string(current_size.x);
            std::string h_str = std::to_string(current_size.y);
            std::string error_message = "";

            InputOption input_opt;
            auto width_input = Input(&w_str, "Width", input_opt);
            auto height_input = Input(&h_str, "Height", input_opt);

            auto container = Container::Vertical({width_input,
                                                  height_input});

            auto screen = ScreenInteractive::Fullscreen();
            bool is_confirmed = false;
            int final_width = current_size.x;
            int final_height = current_size.y;

            auto ui_renderer = Renderer(container, [&]() -> Element
                                        { return window(
                                                     text(" RESIZE MAP ") | bold | color(Color::Green) | hcenter,
                                                     vbox({text("Current Map: " + current_map.getName() + " [" + std::to_string(current_size.x) + "x" + std::to_string(current_size.y) + "]") | dim | hcenter,
                                                           separator(),
                                                           text("Enter New Dimensions:") | dim,
                                                           hbox(text(" Width:  "), width_input->Render() | border),
                                                           hbox(text(" Height: "), height_input->Render() | border),
                                                           separator(),
                                                           text(error_message) | color(Color::RedLight) | hcenter,
                                                           text("Up/Down/Tab: Navigate | Enter: Confirm | 'q': Cancel") | dim | hcenter})) |
                                                 center; });

            auto event_handler = CatchEvent(ui_renderer, [&](const Event &event)
                                            {
                if (event == Event::Return) {
                    try {
                        int parsed_w = std::stoi(w_str);
                        int parsed_h = std::stoi(h_str);

                        if (parsed_w < 1 || parsed_h < 1) {
                            error_message = "ERROR: Dimensions must be greater than 0!";
                            return true;
                        }

                        final_width = parsed_w;
                        final_height = parsed_h;
                        is_confirmed = true;
                        screen.Exit();
                        return true;
                    } catch (...) {
                        error_message = "ERROR: Invalid input! Please enter numeric values.";
                        return true;
                    }
                }
                if (event == Event::Character("q") || event == Event::Character("Q")) {
                    is_confirmed = false;
                    screen.Exit();
                    return true;
                }
                return false; });

            screen.Loop(event_handler);

            if (!is_confirmed)
            {
                logger_->info("MAP RESIZE CANCELLED.");
                return;
            }

            logger_->info("REGENERATING MAP WITH NEW SIZE...");
            auto new_map = std::make_unique<Core::Models::Map>(current_map.getName(), final_width, final_height);
            project.setMap(std::move(new_map));

            logger_->info("MAP RESIZED TO " + std::to_string(final_width) + "x" + std::to_string(final_height) + "!");
        }
        std::string getName() const override { return "Resize Map"; }
    };

}