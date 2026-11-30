#pragma once

#include "../utils/id-generator.h"

#include <string>

namespace Engine::Core::Models
{

	struct Vec2
	{
		short x;
		short y;
	};

	class Map
	{
	private:
		std::string name_;
		std::string id_;
		short width_;
		short height_;

	public:
		Map(std::string name, short width, short height)
			: name_(std::move(name)), id_(Utils::generateId()), width_(width), height_(height) {}

		~Map() = default;

		Map(const Map &) = delete;

		Map &operator=(const Map &) = delete;

		Map(Map &&) noexcept = default;

		Map &operator=(Map &&) noexcept = default;

		std::string getName() const { return name_; }
		Vec2 getSize() const { return {width_, height_}; }
		std::string getId() const { return id_; }
		void setId(std::string id) { id_ = std::move(id); }

		// UI-facing coordinates are 1-based: (1,1) is the top-left cell.
		bool isInBounds(short x, short y) const
		{
			return x >= 1 && x <= width_ && y >= 1 && y <= height_;
		}
		bool isInBounds(const Vec2 &position) const
		{
			return isInBounds(position.x, position.y);
		}
	};
}