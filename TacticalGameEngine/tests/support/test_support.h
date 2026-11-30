#pragma once

#include <core/interfaces/ILogger.h>
#include <core/utils/id-generator.h>

#include <filesystem>
#include <memory>
#include <string>
#include <system_error>
#include <vector>

class FakeLogger final : public Engine::Core::Interfaces::ILogger
{
public:
    void info(const std::string &message) override { infos.push_back(message); }
    void warn(const std::string &message) override { warnings.push_back(message); }
    void errror(const std::string &message) override { errors.push_back(message); }

    std::vector<std::string> infos;
    std::vector<std::string> warnings;
    std::vector<std::string> errors;
};

class TempDir
{
public:
    TempDir()
        : path_(std::filesystem::temp_directory_path() /
                ("tge_test_" + Engine::Core::Utils::generateId()))
    {
        std::filesystem::create_directories(path_);
    }

    ~TempDir()
    {
        std::error_code error;
        std::filesystem::remove_all(path_, error);
    }

    TempDir(const TempDir &) = delete;
    TempDir &operator=(const TempDir &) = delete;

    const std::filesystem::path &path() const { return path_; }

private:
    std::filesystem::path path_;
};
