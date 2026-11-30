#include <gtest/gtest.h>

#include <core/interfaces/IGamePresenter.h>
#include <core/models/project.h>
#include <core/runtime/game-engine.h>

#include "support/test_support.h"

namespace Models = Engine::Core::Models;
namespace Runtime = Engine::Core::Runtime;
using Models::Map;
using Models::Project;
using Models::Unit;

namespace
{
    class PresenterStub final : public Engine::Core::Interfaces::IGamePresenter
    {
    public:
        bool present(const Models::Project &) const override
        {
            ++calls;
            return keep_running;
        }

        bool keep_running = true;
        mutable int calls = 0;
    };

    struct BoundsCase
    {
        short x;
        short y;
        bool expected;
    };

    struct PlacementCase
    {
        short x;
        short y;
        bool expected;
    };

    class MapBoundsParameterizedTest : public testing::TestWithParam<BoundsCase>
    {
    };

    class PlacementParameterizedTest : public testing::TestWithParam<PlacementCase>
    {
    };
}

TEST(MapTest, ValidatesOneBasedCoordinatesAndRejectsOutOfBounds)
{
    const Map map("Arena", 10, 8);

    EXPECT_EQ(map.getSize().x, 10);
    EXPECT_EQ(map.getSize().y, 8);
    EXPECT_TRUE(map.isInBounds(1, 1));
    EXPECT_TRUE(map.isInBounds(10, 8));
    EXPECT_FALSE(map.isInBounds(0, 1));
    EXPECT_FALSE(map.isInBounds(1, 0));
    EXPECT_FALSE(map.isInBounds(11, 8));
    EXPECT_FALSE(map.isInBounds(10, 9));
}

TEST_P(MapBoundsParameterizedTest, ChecksCoordinatesAgainstMapBounds)
{
    const Map map("Arena", 10, 8);
    const auto &[x, y, expected] = GetParam();

    EXPECT_EQ(map.isInBounds(x, y), expected)
        << "coordinate: (" << x << ", " << y << ")";
}

INSTANTIATE_TEST_SUITE_P(
    Bounds,
    MapBoundsParameterizedTest,
    testing::Values(
        BoundsCase{1, 1, true},
        BoundsCase{10, 8, true},
        BoundsCase{0, 1, false},
        BoundsCase{11, 8, false}));

TEST_P(PlacementParameterizedTest, PlacesOnlyValidCoordinates)
{
    auto logger = std::make_shared<FakeLogger>();
    Project project("Campaign", logger);
    auto unit = std::make_unique<Unit>("Scout", "FRIEND");
    const std::string unit_id = unit->getId();
    project.addUnitToPool(std::move(unit));

    const auto &[x, y, expected] = GetParam();
    EXPECT_EQ(project.placeUnit(unit_id, x, y), expected)
        << "coordinate: (" << x << ", " << y << ")";
    EXPECT_EQ(project.getUnitPool().size(), expected ? 0u : 1u);
    EXPECT_EQ(project.getUnitsInWorld().size(), expected ? 1u : 0u);
}

INSTANTIATE_TEST_SUITE_P(
    Placement,
    PlacementParameterizedTest,
    testing::Values(
        PlacementCase{1, 1, true},
        PlacementCase{10, 10, true},
        PlacementCase{0, 1, false},
        PlacementCase{11, 10, false}));

TEST(ProjectPlacementTest, RejectsUnknownUnitAndOutOfBoundsCoordinates)
{
    auto logger = std::make_shared<FakeLogger>();
    Project project("Campaign", logger);

    EXPECT_FALSE(project.placeUnit("missing-id", 1, 1));

    auto unit = std::make_unique<Unit>("Scout", "FRIEND");
    const std::string unit_id = unit->getId();
    project.addUnitToPool(std::move(unit));

    EXPECT_FALSE(project.placeUnit("missing-id", 1, 1));
    EXPECT_FALSE(project.placeUnit(unit_id, 0, 1));
    EXPECT_FALSE(project.placeUnit(unit_id, 11, 1));
    EXPECT_EQ(project.getUnitPool().size(), 1u);
    EXPECT_FALSE(project.getUnitPool().front()->isPlaced());
    EXPECT_TRUE(project.getUnitsInWorld().empty());
}

TEST(ProjectPlacementTest, MovesUnitToWorldAndRejectsOccupiedCell)
{
    auto logger = std::make_shared<FakeLogger>();
    Project project("Campaign", logger);
    auto first = std::make_unique<Unit>("Scout", "FRIEND");
    auto second = std::make_unique<Unit>("Raider", "ENEMY");
    const std::string first_id = first->getId();
    const std::string second_id = second->getId();
    project.addUnitToPool(std::move(first));
    project.addUnitToPool(std::move(second));

    const bool first_placed = project.placeUnit(first_id, 2, 3);
    const bool overlap_rejected = project.placeUnit(second_id, 2, 3);
    const bool second_placed = project.placeUnit(second_id, 4, 5);

    EXPECT_TRUE(first_placed);
    EXPECT_FALSE(overlap_rejected);
    EXPECT_TRUE(second_placed);
    EXPECT_TRUE(project.getUnitPool().empty());
    ASSERT_EQ(project.getUnitsInWorld().size(), 2u);
    EXPECT_EQ(project.getUnitsInWorld()[0]->getPosition()->x, 2);
    EXPECT_EQ(project.getUnitsInWorld()[0]->getPosition()->y, 3);
    EXPECT_EQ(project.getUnitsInWorld()[1]->getPosition()->x, 4);
    EXPECT_EQ(project.getUnitsInWorld()[1]->getPosition()->y, 5);
}

TEST(GameEngineTest, StartsAndStopsFollowingPresenterDecision)
{
    auto logger = std::make_shared<FakeLogger>();
    auto presenter = std::make_shared<PresenterStub>();
    Runtime::GameEngine engine(
        std::make_unique<Project>("EngineTest", logger), logger, presenter);

    EXPECT_FALSE(engine.isActive());
    engine.update();
    EXPECT_EQ(presenter->calls, 0);

    engine.start();
    EXPECT_TRUE(engine.isActive());
    engine.update();
    EXPECT_TRUE(engine.isActive());
    EXPECT_EQ(presenter->calls, 1);

    presenter->keep_running = false;
    engine.update();
    EXPECT_FALSE(engine.isActive());
    EXPECT_EQ(presenter->calls, 2);
}
