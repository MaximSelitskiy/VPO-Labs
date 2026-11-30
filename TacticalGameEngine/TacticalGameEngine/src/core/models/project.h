#pragma once

#include "../interfaces/ILogger.h"

#include <algorithm>
#include <vector>
#include <string>
#include <memory>
#include "item.h"
#include "unit.h"
#include "map.h"

namespace Engine::Core::Models
{

	class Project
	{
	private:
		std::string name_;
		std::unique_ptr<Map> active_map_;
		// WORLD
		std::vector<std::unique_ptr<Unit>> units_in_world_;
		std::vector<std::unique_ptr<Item>> items_in_world_;
		// OBJECT POLL
		std::vector<std::unique_ptr<Unit>> unit_pool_;
		std::vector<std::unique_ptr<Item>> item_pool_;
		// INFO FOR CREATION
		std::vector<std::string> allowed_unit_types_;
		std::vector<std::string> allowed_item_types_;

		std::shared_ptr<Interfaces::ILogger> logger_;

	public:
		Project(std::string name, std::shared_ptr<Interfaces::ILogger> logger) : name_(std::move(name)), logger_(std::move(logger))
		{
			active_map_ = std::make_unique<Map>("Deafult Map", 10, 10);

			allowed_unit_types_ = {"ENEMY", "FRIEND"};
			allowed_item_types_ = {"WEAPON", "POTION"};
		}

		~Project() = default;

		Project(const Project &) = delete;

		Project &operator=(const Project &) = delete;

		Project(Project &&) noexcept = default;

		Project &operator=(Project &&) noexcept = default;

		std::string getName() const
		{
			return name_;
		}
		void setName(std::string name) { name_ = std::move(name); }

		Map &getMap() { return *active_map_; }
		const Map &getMap() const { return *active_map_; }
		void setMap(std::unique_ptr<Map> new_map)
		{
			active_map_ = std::move(new_map);
		}

		void addUnitType(const std::string &new_unit_type)
		{
			allowed_unit_types_.push_back(new_unit_type);
		}
		std::vector<std::string> getAvailableUnitTypes() const { return allowed_unit_types_; }

		void addItemType(const std::string &new_item_type)
		{
			allowed_item_types_.push_back(new_item_type);
		}
		std::vector<std::string> getAvailableItemTypes() const { return allowed_item_types_; }

		void spawnUnit(std::unique_ptr<Unit> new_unit)
		{
			units_in_world_.push_back(std::move(new_unit));
		}

		// Atomically moves a pooled unit to the world if the cell is valid and free.
		bool placeUnit(const std::string &unit_id, short x, short y)
		{
			if (!active_map_ || !active_map_->isInBounds(x, y))
				return false;

			auto pooled = std::find_if(unit_pool_.begin(), unit_pool_.end(),
									   [&unit_id](const auto &unit)
									   { return unit && unit->getId() == unit_id; });
			if (pooled == unit_pool_.end())
				return false;

			const bool cell_occupied = std::any_of(units_in_world_.begin(), units_in_world_.end(),
												   [x, y](const auto &unit)
												   {
													   if (!unit || !unit->isPlaced())
														   return false;
													   const auto position = unit->getPosition();
													   return position->x == x && position->y == y;
												   });
			if (cell_occupied)
				return false;

			(*pooled)->setPosition(x, y);
			units_in_world_.push_back(std::move(*pooled));
			unit_pool_.erase(pooled);
			return true;
		}
		void spawnItem(std::unique_ptr<Item> new_item)
		{
			items_in_world_.push_back(std::move(new_item));
		}
		const std::vector<std::unique_ptr<Unit>> &getUnitsInWorld() const
		{
			return units_in_world_;
		} // почитать про геттеры с unique_ptr
		const std::vector<std::unique_ptr<Item>> &getItemsInWorld() const
		{
			return items_in_world_;
		}
		void removeUnit(std::string id)
		{
			std::erase_if(units_in_world_, [&id](const auto &unit)
						  { return unit->getId() == id; }); // разобрать лямбду
		}

		// OBJECT POOL
		void addUnitToPool(std::unique_ptr<Unit> new_unit)
		{
			unit_pool_.push_back(std::move(new_unit));
		}
		const std::vector<std::unique_ptr<Unit>> &getUnitPool() const { return unit_pool_; }

		std::vector<std::unique_ptr<Unit>> &getUnitPool() { return unit_pool_; }

		void addItemToPool(std::unique_ptr<Item> new_item)
		{
			item_pool_.push_back(std::move(new_item));
		}
		const std::vector<std::unique_ptr<Item>> &getItemPool() const { return item_pool_; }

		std::vector<std::unique_ptr<Item>> &getItemPool() { return item_pool_; }

		bool assignItemToUnit(const std::string &itemId, const std::string &unitId)
		{
			const auto item_it = std::find_if(item_pool_.begin(), item_pool_.end(),
											 [&itemId](const auto &item)
											 { return item && item->getId() == itemId; });
			if (item_it == item_pool_.end())
				return false;

			Unit *recipient = nullptr;
			const auto find_recipient = [&unitId](const auto &unit)
			{
				return unit && unit->getId() == unitId;
			};
			const auto pooled_unit = std::find_if(unit_pool_.begin(), unit_pool_.end(), find_recipient);
			if (pooled_unit != unit_pool_.end())
			{
				recipient = pooled_unit->get();
			}
			else
			{
				const auto world_unit = std::find_if(units_in_world_.begin(), units_in_world_.end(), find_recipient);
				if (world_unit != units_in_world_.end())
					recipient = world_unit->get();
			}

			if (!recipient)
				return false;

			recipient->addItem(std::move(*item_it));
			item_pool_.erase(item_it);
			return true;
		}
	};

}