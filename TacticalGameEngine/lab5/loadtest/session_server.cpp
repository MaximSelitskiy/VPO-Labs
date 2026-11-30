// Load-test session adapter for Tactical Game Engine.
//
// The application is a local TUI without an HTTP API or a database.  This
// adapter keeps one real application session (Project + JsonProjectRepository)
// alive per virtual user and exposes the same operations over a line-oriented
// JSON protocol.  Locust drives one adapter process per virtual user.
//
// It deliberately uses the production model and repository code; the only
// non-production part is the transport and the headless frame traversal that
// mirrors GameTerminalPresenter's map loop.

#include <core/models/project.h>
#include <infrastcructure/logging/logger_file.h>
#include <infrastcructure/persistance/json_project_repository.h>

#include <nlohmann/json.hpp>
#include <ftxui/dom/elements.hpp>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <iostream>
#include <memory>
#include <string>
#include <string_view>

namespace Models = Engine::Core::Models;
namespace Persistence = Engine::Infrastructure::Persistence;
namespace Logging = Engine::Infrastructure::Logging;

namespace
{
    using json = nlohmann::json;

    struct Session
    {
        Persistence::JsonProjectRepository repository;
        std::unique_ptr<Models::Project> project;
        std::string save_name = "project.json";
        std::size_t place_cursor = 0;
        std::uint64_t create_unit_count = 0;
        std::uint64_t create_item_count = 0;
        std::uint64_t place_count = 0;
        std::uint64_t assign_count = 0;
        std::uint64_t save_count = 0;
        std::uint64_t load_count = 0;
        std::uint64_t render_count = 0;
        std::uint64_t negative_count = 0;

        Session(std::shared_ptr<Engine::Core::Interfaces::ILogger> logger,
                int map_width, int map_height, int units, int items, int world_units)
            : repository(logger),
              project(std::make_unique<Models::Project>("loadtest_project", std::move(logger)))
        {
            project->setMap(std::make_unique<Models::Map>("Load Map", static_cast<short>(map_width),
                                                          static_cast<short>(map_height)));
            const int capacity = map_width * map_height;
            const int placed = std::min({units, world_units, capacity});
            for (int i = 0; i < placed; ++i)
            {
                auto unit = std::make_unique<Models::Unit>(
                    "Unit_" + std::to_string(i), (i % 2 == 0) ? "FRIEND" : "ENEMY");
                unit->setPosition(static_cast<short>(i % map_width + 1),
                                  static_cast<short>(i / map_width + 1));
                project->spawnUnit(std::move(unit));
            }
            for (int i = placed; i < units; ++i)
            {
                project->addUnitToPool(std::make_unique<Models::Unit>(
                    "Unit_" + std::to_string(i), (i % 2 == 0) ? "FRIEND" : "ENEMY"));
            }
            for (int i = 0; i < items; ++i)
            {
                project->addItemToPool(std::make_unique<Models::Item>(
                    "Item_" + std::to_string(i), (i % 2 == 0) ? "WEAPON" : "POTION"));
            }
        }
    };

    std::string toString(const json &value)
    {
        return value.dump();
    }

    json ok(std::string_view op)
    {
        return json{{"ok", true}, {"op", op}};
    }

    json fail(std::string_view op, std::string_view error)
    {
        return json{{"ok", false}, {"op", op}, {"error", error}};
    }

    bool parsePositiveInt(const json &request, const char *key, int fallback, int &out)
    {
        if (!request.contains(key))
        {
            out = fallback;
            return true;
        }
        if (!request[key].is_number_integer())
            return false;
        out = request[key].get<int>();
        return true;
    }

    bool findPooledUnit(Models::Project &project, std::string &unit_id)
    {
        for (const auto &unit : project.getUnitPool())
        {
            if (unit && !unit->isPlaced())
            {
                unit_id = unit->getId();
                return true;
            }
        }
        return false;
    }

    bool placeNextFreeCell(Models::Project &project, std::size_t &cursor, int &out_x, int &out_y)
    {
        const auto size = project.getMap().getSize();
        const auto total = static_cast<std::size_t>(size.x) * static_cast<std::size_t>(size.y);
        if (total == 0)
            return false;

        std::string unit_id;
        if (!findPooledUnit(project, unit_id))
            return false;

        for (std::size_t attempt = 0; attempt < total; ++attempt)
        {
            const std::size_t index = cursor++ % total;
            const auto x = static_cast<short>(index % static_cast<std::size_t>(size.x) + 1);
            const auto y = static_cast<short>(index / static_cast<std::size_t>(size.x) + 1);
            if (project.placeUnit(unit_id, x, y))
            {
                out_x = x;
                out_y = y;
                return true;
            }
        }
        return false;
    }

    json handleRequest(Session &session, const json &request)
    {
        if (!request.is_object() || !request.contains("cmd") || !request["cmd"].is_string())
            return fail("unknown", "missing cmd");

        const std::string cmd = request["cmd"].get<std::string>();

        if (cmd == "quit")
            return ok(cmd);

        if (cmd == "snapshot")
        {
            auto response = ok(cmd);
            response["map_w"] = session.project->getMap().getSize().x;
            response["map_h"] = session.project->getMap().getSize().y;
            response["unit_pool"] = session.project->getUnitPool().size();
            response["units_in_world"] = session.project->getUnitsInWorld().size();
            response["item_pool"] = session.project->getItemPool().size();
            return response;
        }

        if (cmd == "create_unit")
        {
            const std::string name = request.value("name", "Scout_" + std::to_string(session.create_unit_count));
            const std::string type = request.value("type", (session.create_unit_count % 2 == 0) ? "FRIEND" : "ENEMY");
            session.project->addUnitToPool(std::make_unique<Models::Unit>(name, type));
            ++session.create_unit_count;
            auto response = ok(cmd);
            response["unit_pool"] = session.project->getUnitPool().size();
            return response;
        }

        if (cmd == "create_item")
        {
            const std::string name = request.value("name", "Item_" + std::to_string(session.create_item_count));
            const std::string type = request.value("type", (session.create_item_count % 2 == 0) ? "WEAPON" : "POTION");
            session.project->addItemToPool(std::make_unique<Models::Item>(name, type));
            ++session.create_item_count;
            auto response = ok(cmd);
            response["item_pool"] = session.project->getItemPool().size();
            return response;
        }

        if (cmd == "place")
        {
            int x = 0;
            int y = 0;
            const bool explicit_coordinates = request.contains("x") && request.contains("y");
            bool placed = false;
            if (explicit_coordinates)
            {
                if (!request["x"].is_number_integer() || !request["y"].is_number_integer())
                    return fail(cmd, "x/y must be integers");
                x = request["x"].get<int>();
                y = request["y"].get<int>();
                std::string unit_id;
                if (!findPooledUnit(*session.project, unit_id))
                {
                    auto unit = std::make_unique<Models::Unit>("AutoUnit", "FRIEND");
                    unit_id = unit->getId();
                    session.project->addUnitToPool(std::move(unit));
                }
                placed = session.project->placeUnit(unit_id, static_cast<short>(x), static_cast<short>(y));
            }
            else
            {
                std::string unit_id;
                if (!findPooledUnit(*session.project, unit_id))
                    session.project->addUnitToPool(std::make_unique<Models::Unit>("AutoUnit", "FRIEND"));
                placed = placeNextFreeCell(*session.project, session.place_cursor, x, y);
            }

            if (!placed)
            {
                ++session.negative_count;
                return fail(cmd, "cell occupied or coordinates out of bounds");
            }
            ++session.place_count;
            auto response = ok(cmd);
            response["x"] = x;
            response["y"] = y;
            response["units_in_world"] = session.project->getUnitsInWorld().size();
            return response;
        }

        if (cmd == "assign")
        {
            if (session.project->getItemPool().empty())
                session.project->addItemToPool(std::make_unique<Models::Item>("AutoItem", "POTION"));

            std::string unit_id;
            if (!findPooledUnit(*session.project, unit_id))
            {
                auto unit = std::make_unique<Models::Unit>("AutoUnit", "FRIEND");
                unit_id = unit->getId();
                session.project->addUnitToPool(std::move(unit));
            }

            const auto &item = session.project->getItemPool().front();
            const std::string item_id = item ? item->getId() : std::string{};
            if (item_id.empty() || !session.project->assignItemToUnit(item_id, unit_id))
                return fail(cmd, "assign failed");

            ++session.assign_count;
            auto response = ok(cmd);
            response["item_pool"] = session.project->getItemPool().size();
            return response;
        }

        if (cmd == "resize")
        {
            int width = 0;
            int height = 0;
            if (!parsePositiveInt(request, "width", session.project->getMap().getSize().x, width) ||
                !parsePositiveInt(request, "height", session.project->getMap().getSize().y, height))
                return fail(cmd, "width/height must be integers");
            if (width < 1 || width > 200 || height < 1 || height > 200)
                return fail(cmd, "width/height must be in 1..200");

            const std::string name = session.project->getMap().getName();
            session.project->setMap(std::make_unique<Models::Map>(name, static_cast<short>(width),
                                                                  static_cast<short>(height)));
            auto response = ok(cmd);
            response["map_w"] = width;
            response["map_h"] = height;
            return response;
        }

        if (cmd == "save")
        {
            session.save_name = request.value("name", session.save_name);
            if (session.save_name.find("..") != std::string::npos ||
                session.save_name.find('/') != std::string::npos ||
                session.save_name.find('\\') != std::string::npos)
                return fail(cmd, "invalid save name");

            const auto path = std::filesystem::path("saves") / (session.save_name + ".json");
            session.repository.save(*session.project, path.string());
            const auto size = std::filesystem::exists(path) ? std::filesystem::file_size(path) : 0;
            if (size == 0)
                return fail(cmd, "save produced no file");

            ++session.save_count;
            auto response = ok(cmd);
            response["bytes"] = size;
            return response;
        }

        if (cmd == "load")
        {
            session.save_name = request.value("name", session.save_name);
            const auto path = std::filesystem::path("saves") / (session.save_name + ".json");
            bool auto_saved = false;
            if (!std::filesystem::exists(path))
            {
                // A real user can press Load before Save.  Create the baseline
                // snapshot once so that the load path is still exercised instead
                // of turning a normal first action into a test failure.
                session.repository.save(*session.project, path.string());
                auto_saved = true;
            }

            auto loaded = session.repository.load(path.string());
            if (!loaded)
                return fail(cmd, "load returned null");

            session.project = std::move(loaded);
            ++session.load_count;
            auto response = ok(cmd);
            response["auto_saved"] = auto_saved;
            response["unit_pool"] = session.project->getUnitPool().size();
            response["units_in_world"] = session.project->getUnitsInWorld().size();
            response["item_pool"] = session.project->getItemPool().size();
            return response;
        }

        if (cmd == "render")
        {
            // Mirrors GameTerminalPresenter::present(): O(W*H*U) grid scan,
            // FTXUI Element construction and a linear HUD scan.  The screen is
            // not opened, but the DOM/allocation work is the same.
            using namespace ftxui;
            const auto &map = session.project->getMap();
            const auto map_size = map.getSize();
            const auto &units = session.project->getUnitsInWorld();
            std::uint64_t cells = 0;
            std::uint64_t drawn = 0;

            std::vector<std::vector<Element>> grid_rows;
            for (int y = 0; y < map_size.y; ++y)
            {
                std::vector<Element> current_row;
                for (int x = 0; x < map_size.x; ++x)
                {
                    ++cells;
                    std::string cell_text = ". ";
                    bool unit_found = false;
                    std::string unit_type;
                    for (const auto &unit : units)
                    {
                        if (unit)
                        {
                            const auto position = unit->getPosition();
                            if (position && x == position->x && y == position->y)
                            {
                                const char symbol = unit->getType().empty() ? 'U' : unit->getType()[0];
                                cell_text = std::string(1, symbol);
                                unit_type = unit->getType();
                                unit_found = true;
                                ++drawn;
                                break;
                            }
                        }
                    }

                    Element cell = text(cell_text);
                    if (unit_found)
                    {
                        if (unit_type == "ENEMY")
                            cell = cell | color(Color::Red) | bold;
                        else if (unit_type == "FRIEND")
                            cell = cell | color(Color::Green) | bold;
                        else
                            cell = cell | color(Color::Yellow);
                    }
                    else
                    {
                        cell = cell | color(Color::GrayDark);
                    }
                    current_row.push_back(std::move(cell));
                }
                grid_rows.push_back(std::move(current_row));
            }

            const std::string map_title = " MAP: " + map.getName() + " (" +
                                          std::to_string(map_size.x) + "x" + std::to_string(map_size.y) + ") ";
            Element map_window = window(text(map_title) | bold | color(Color::Blue),
                                        gridbox(grid_rows) | center) |
                                 center;

            std::vector<Element> hud_elements;
            hud_elements.push_back(text("UNITS IN WORLD:") | bold | color(Color::BlueLight));
            std::uint64_t hud_units = 0;
            for (const auto &unit : units)
            {
                if (unit)
                {
                    const auto position = unit->getPosition();
                    if (!position)
                        continue;
                    const std::string info = " - [" + unit->getType() + "] " + unit->getName() +
                                             " at (" + std::to_string(position->x) + ", " +
                                             std::to_string(position->y) + ")";
                    Element unit_text = text(info);
                    if (unit->getType() == "ENEMY")
                        unit_text = unit_text | color(Color::RedLight);
                    else if (unit->getType() == "FRIEND")
                        unit_text = unit_text | color(Color::GreenLight);
                    hud_elements.push_back(std::move(unit_text));
                    ++hud_units;
                }
            }
            if (hud_units == 0)
                hud_elements.push_back(text(" NO UNITS PLACED ON MAP") | dim);
            hud_elements.push_back(separator());
            hud_elements.push_back(text("Press Enter to continue simulation (q to exit to Editor)...") | italic);

            Element hud_content = vbox(std::move(hud_elements));
            Element limited_hud = hud_content | size(HEIGHT, LESS_THAN, 8);
            Element hud_window = window(text(" HUD ") | bold | color(Color::Blue), limited_hud);
            Element frame = vbox({map_window, hud_window}) | center;

            ++session.render_count;
            auto response = ok(cmd);
            response["cells"] = cells;
            response["units"] = units.size();
            response["drawn"] = drawn;
            response["hud_units"] = hud_units;
            response["checks"] = cells * units.size();
            response["element_ptr"] = reinterpret_cast<std::uintptr_t>(frame.get());
            return response;
        }

        if (cmd == "negative_place")
        {
            std::string unit_id;
            if (!findPooledUnit(*session.project, unit_id))
                session.project->addUnitToPool(std::make_unique<Models::Unit>("NegativeUnit", "ENEMY"));
            findPooledUnit(*session.project, unit_id);
            const bool placed = session.project->placeUnit(unit_id, 0, 0);
            ++session.negative_count;
            if (placed)
                return fail(cmd, "out-of-bounds placement unexpectedly succeeded");
            auto response = fail(cmd, "out-of-bounds placement rejected");
            response["expected_rejection"] = true;
            return response;
        }

        return fail(cmd, "unknown command");
    }

    std::shared_ptr<Engine::Core::Interfaces::ILogger> makeLogger()
    {
        return std::make_shared<Logging::LoggerFile>("logs/app.log");
    }
}

int main(int argc, char **argv)
{
    int map_width = 100;
    int map_height = 100;
    int units = 200;
    int items = 100;
    int world_units = 150;

    try
    {
        if (argc > 1)
            map_width = std::stoi(argv[1]);
        if (argc > 2)
            map_height = std::stoi(argv[2]);
        if (argc > 3)
            units = std::stoi(argv[3]);
        if (argc > 4)
            items = std::stoi(argv[4]);
        if (argc > 5)
            world_units = std::stoi(argv[5]);
    }
    catch (const std::exception &error)
    {
        std::cerr << "invalid arguments: " << error.what() << '\n';
        return 2;
    }

    if (map_width < 1 || map_width > 200 || map_height < 1 || map_height > 200 ||
        units < 0 || items < 0 || world_units < 0)
    {
        std::cerr << "map must be 1..200 and counts must be non-negative\n";
        return 2;
    }

    try
    {
        std::filesystem::create_directories("saves");
        std::filesystem::create_directories("logs");

        auto logger = makeLogger();
        Session session(logger, map_width, map_height, units, items, world_units);

        auto ready = ok("ready");
        ready["map_w"] = map_width;
        ready["map_h"] = map_height;
        ready["units"] = units;
        ready["items"] = items;
        ready["world_units"] = std::min({units, world_units, map_width * map_height});
        std::cout << toString(ready) << '\n' << std::flush;

        std::string line;
        while (std::getline(std::cin, line))
        {
            if (line.empty())
                continue;

            json request;
            try
            {
                request = json::parse(line);
            }
            catch (const std::exception &error)
            {
                std::cout << toString(fail("parse", error.what())) << '\n' << std::flush;
                continue;
            }

            if (request.value("cmd", std::string{}) == "quit")
            {
                std::cout << toString(ok("quit")) << '\n' << std::flush;
                break;
            }

            try
            {
                std::cout << toString(handleRequest(session, request)) << '\n' << std::flush;
            }
            catch (const std::exception &error)
            {
                std::cout << toString(fail("exception", error.what())) << '\n' << std::flush;
            }
        }
    }
    catch (const std::exception &error)
    {
        std::cerr << "fatal: " << error.what() << '\n';
        return 1;
    }

    return 0;
}
