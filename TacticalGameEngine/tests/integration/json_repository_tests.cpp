#include <gtest/gtest.h>

#include <core/models/project.h>
#include <infrastcructure/persistance/json_project_repository.h>

#include <filesystem>

#include "support/test_support.h"

namespace Models = Engine::Core::Models;
namespace Persistence = Engine::Infrastructure::Persistence;
using Models::Item;
using Models::Map;
using Models::Project;
using Models::Unit;

TEST(JsonProjectRepositoryTest, SaveLoadRoundTripPreservesProjectGraph)
{
    TempDir temp_dir;
    auto logger = std::make_shared<FakeLogger>();
    Persistence::JsonProjectRepository repository(logger);
    Project project("Border Campaign", logger);
    project.setMap(std::make_unique<Map>("Border", 6, 4));

    auto pooled = std::make_unique<Unit>("Scout", "FRIEND");
    const std::string pooled_id = pooled->getId();
    project.addUnitToPool(std::move(pooled));

    auto placed = std::make_unique<Unit>("Raider", "ENEMY");
    const std::string placed_id = placed->getId();
    placed->setPosition(3, 2);
    auto relic = std::make_unique<Item>("Relic", "POTION");
    const std::string relic_id = relic->getId();
    placed->addItem(std::move(relic));
    project.spawnUnit(std::move(placed));

    auto potion = std::make_unique<Item>("Potion", "POTION");
    project.addItemToPool(std::move(potion));

    const std::filesystem::path file = temp_dir.path() / "campaign.json";

    repository.save(project, file.string());
    auto loaded = repository.load(file.string());

    ASSERT_TRUE(loaded);
    EXPECT_EQ(loaded->getName(), "Border Campaign");
    EXPECT_EQ(loaded->getMap().getName(), "Border");
    EXPECT_EQ(loaded->getMap().getSize().x, 6);
    EXPECT_EQ(loaded->getMap().getSize().y, 4);

    ASSERT_EQ(loaded->getUnitPool().size(), 1u);
    EXPECT_EQ(loaded->getUnitPool()[0]->getId(), pooled_id);
    EXPECT_EQ(loaded->getUnitPool()[0]->getName(), "Scout");
    EXPECT_FALSE(loaded->getUnitPool()[0]->isPlaced());

    ASSERT_EQ(loaded->getUnitsInWorld().size(), 1u);
    const auto &restored = loaded->getUnitsInWorld()[0];
    EXPECT_EQ(restored->getId(), placed_id);
    EXPECT_EQ(restored->getType(), "ENEMY");
    ASSERT_TRUE(restored->isPlaced());
    EXPECT_EQ(restored->getPosition()->x, 3);
    EXPECT_EQ(restored->getPosition()->y, 2);
    ASSERT_EQ(restored->getInventory().size(), 1u);
    EXPECT_EQ(restored->getInventory()[0]->getId(), relic_id);
    EXPECT_EQ(restored->getInventory()[0]->getName(), "Relic");

    ASSERT_EQ(loaded->getItemPool().size(), 1u);
    EXPECT_EQ(loaded->getItemPool()[0]->getName(), "Potion");
    EXPECT_EQ(loaded->getItemPool()[0]->getType(), "POTION");
}

TEST(JsonProjectRepositoryTest, MissingFilesAreRejectedWithoutThrowingOrCreatingArtifacts)
{
    TempDir temp_dir;
    auto logger = std::make_shared<FakeLogger>();
    Persistence::JsonProjectRepository repository(logger);
    Project project("No Files", logger);
    const std::filesystem::path missing_file = temp_dir.path() / "missing.json";
    const std::filesystem::path unwritable_file =
        temp_dir.path() / "missing-directory" / "project.json";

    std::unique_ptr<Project> loaded;
    EXPECT_NO_THROW(loaded = repository.load(missing_file.string()));
    EXPECT_NO_THROW(repository.save(project, unwritable_file.string()));

    EXPECT_EQ(loaded, nullptr);
    EXPECT_FALSE(std::filesystem::exists(unwritable_file));
    EXPECT_FALSE(logger->errors.empty());
}
