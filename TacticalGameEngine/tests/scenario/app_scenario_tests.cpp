#include <gtest/gtest.h>

#include <adapters/shared/state-manager.h>
#include <core/models/project.h>
#include <infrastcructure/persistance/json_project_repository.h>

#include <filesystem>

#include "support/test_support.h"

namespace Models = Engine::Core::Models;
namespace Adapters = Engine::Adapters;
namespace Persistence = Engine::Infrastructure::Persistence;
using Models::Item;
using Models::Project;
using Models::Unit;

TEST(AppLifecycleScenario, EditorRuntimeEditorPreservesProject)
{
    auto logger = std::make_shared<FakeLogger>();
    auto repository = std::make_shared<Persistence::JsonProjectRepository>(logger);
    auto project = std::make_unique<Project>("Campaign", logger);
    auto unit = std::make_unique<Unit>("Scout", "FRIEND");
    const std::string unit_id = unit->getId();
    project->addUnitToPool(std::move(unit));
    Adapters::Shared::StateManager manager(logger, std::move(project), repository);

    ASSERT_EQ(manager.getState(), Adapters::Shared::AppState::Editor);
    manager.changeState(Adapters::Shared::AppState::Runtime);
    const auto runtime_state = manager.getState();
    manager.changeState(Adapters::Shared::AppState::Editor);

    EXPECT_EQ(runtime_state, Adapters::Shared::AppState::Runtime);
    EXPECT_EQ(manager.getState(), Adapters::Shared::AppState::Editor);
    const Models::Project *restored = manager.getActiveProject();
    ASSERT_NE(restored, nullptr);
    EXPECT_EQ(restored->getName(), "Campaign");
    ASSERT_EQ(restored->getUnitPool().size(), 1u);
    EXPECT_EQ(restored->getUnitPool()[0]->getId(), unit_id);
}

TEST(ProjectScenario, CreatePlaceSaveLoadRestoresPlacedUnit)
{
    TempDir temp_dir;
    auto logger = std::make_shared<FakeLogger>();
    Persistence::JsonProjectRepository repository(logger);
    Project project("Skirmish", logger);
    auto unit = std::make_unique<Unit>("Scout", "FRIEND");
    const std::string unit_id = unit->getId();
    project.addUnitToPool(std::move(unit));

    const bool placed = project.placeUnit(unit_id, 2, 3);
    ASSERT_TRUE(placed);
    auto &world_unit = project.getUnitsInWorld().front();
    world_unit->addItem(std::make_unique<Item>("Medkit", "POTION"));
    const std::filesystem::path file = temp_dir.path() / "skirmish.json";
    repository.save(project, file.string());
    auto loaded = repository.load(file.string());

    ASSERT_TRUE(loaded);
    ASSERT_EQ(loaded->getUnitsInWorld().size(), 1u);
    const auto &restored = loaded->getUnitsInWorld()[0];
    EXPECT_EQ(restored->getId(), unit_id);
    ASSERT_TRUE(restored->isPlaced());
    EXPECT_EQ(restored->getPosition()->x, 2);
    EXPECT_EQ(restored->getPosition()->y, 3);
    ASSERT_EQ(restored->getInventory().size(), 1u);
    EXPECT_EQ(restored->getInventory()[0]->getName(), "Medkit");
}
