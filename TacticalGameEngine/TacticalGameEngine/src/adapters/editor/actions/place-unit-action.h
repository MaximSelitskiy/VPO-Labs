#pragma once

#include "../IEditorAction.h"
#include "../../../core/interfaces/ILogger.h"

#include <ftxui/component/screen_interactive.hpp>
#include <ftxui/component/component.hpp>
#include <ftxui/dom/elements.hpp>
#include <string>
#include <vector>

namespace Engine::Adapters::Editor::Actions
{

	class PlaceUnitAction : public IEditorAction
	{
	public:
		PlaceUnitAction(std::shared_ptr<Core::Interfaces::ILogger> logger) : IEditorAction(std::move(logger)) {}

		~PlaceUnitAction() override = default;

		PlaceUnitAction(const PlaceUnitAction &) = delete;

		PlaceUnitAction &operator=(const PlaceUnitAction &) = delete;

		PlaceUnitAction(PlaceUnitAction &&other) noexcept = default;

		PlaceUnitAction &operator=(PlaceUnitAction &&other) noexcept = default;

		void execute(EditorState &editor_state) override
		{
			using namespace ftxui;

			auto &project = editor_state.getEditorProject();
			auto &unit_pool = project.getUnitPool();
			const auto &map = project.getMap();
			const auto &size = map.getSize();

			if (unit_pool.empty())
			{
				logger_->warn("UNIT POOL IS EMPTY");
				return;
			}

			std::vector<std::string> unit_names;
			for (const auto &unit : unit_pool)
			{
				std::string status = unit->isPlaced() ? " [PLACED]" : " [NOT PLACED]";
				unit_names.push_back(unit->getName() + " | " + unit->getType() + status);
			}

			int selected_unit = 0;
			MenuOption menu_opt;
			auto unit_menu = Menu(&unit_names, &selected_unit, menu_opt);

			std::string x_str = "1";
			std::string y_str = "1";
			std::string error_message = "";

			InputOption input_opt;
			auto x_input = Input(&x_str, "X", input_opt);
			auto y_input = Input(&y_str, "Y", input_opt);

			auto container = Container::Vertical({unit_menu,
												  x_input,
												  y_input});

			auto screen = ScreenInteractive::Fullscreen();
			bool is_confirmed = false;
			int final_x = 1;
			int final_y = 1;

			auto ui_renderer = Renderer(container, [&]() -> Element
										{ return window(
													 text(" PLACE UNIT ON MAP ") | bold | color(Color::Green) | hcenter,
													 vbox({text("Select Unit:") | dim,
														   unit_menu->Render() | border | ftxui::size(HEIGHT, LESS_THAN, 6),
														   separator(),
														   text("Enter Coordinates:") | dim,
														   hbox(text(" X: "), x_input->Render() | border),
														   hbox(text(" Y: "), y_input->Render() | border),
														   separator(),
														   text(error_message) | color(Color::RedLight) | hcenter,
														   text("Up/Down/Tab: Navigate | Enter: Place | 'q': Cancel") | dim | hcenter})) |
												 center; });

			auto event_handler = CatchEvent(ui_renderer, [&](const Event &event)
											{
                if (event == Event::Return) {
                    try {
                        int parsed_x = std::stoi(x_str);
                        int parsed_y = std::stoi(y_str);

                        if (parsed_x < 1 || parsed_x > size.x || parsed_y < 1 || parsed_y > size.y) {
                            error_message = "ERROR: Coordinates out of bounds! Map is " + std::to_string(size.x) + "x" + std::to_string(size.y);
                            return true;
                        }

                        final_x = parsed_x;
                        final_y = parsed_y;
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
				logger_->info("ACTION CANCELLED.");
				return;
			}

			const std::string unit_id = unit_pool[selected_unit]->getId();
			if (!project.placeUnit(unit_id, static_cast<short>(final_x), static_cast<short>(final_y)))
			{
				logger_->errror("FAILED TO PLACE UNIT: CELL IS OCCUPIED OR OUT OF BOUNDS");
				return;
			}

			logger_->info("UNIT SUCCESSFULLY PLACED AT X:" + std::to_string(final_x) + " Y:" + std::to_string(final_y) + "!");
		}
		std::string getName() const override { return "Place Unit"; }
	};
}