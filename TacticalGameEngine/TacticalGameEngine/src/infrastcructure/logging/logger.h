#pragma once

#include "../../core/interfaces/ILogger.h"

#include <iostream>

namespace Engine::Infrastructure::Logging
{

	class LoggerConsole : public Core::Interfaces::ILogger
	{
	public:
		LoggerConsole() = default;

		~LoggerConsole() override = default;

		LoggerConsole(const LoggerConsole &) = delete;

		LoggerConsole &operator=(const LoggerConsole &) = delete;

		LoggerConsole(LoggerConsole &&other) noexcept = default;

		LoggerConsole &operator=(LoggerConsole &&other) noexcept = default;

		void info(const std::string &message) override
		{
			std::cout << "[INFO] " << message << '\n';
		}
		void warn(const std::string &message) override
		{
			std::cout << "\033[33m[WARN] " << message << "\033[0m" << '\n';
		}
		void errror(const std::string &message) override
		{
			std::cerr << "\033[31m[ERROR] " << message << "\033[0m" << '\n';
		}
	};
}