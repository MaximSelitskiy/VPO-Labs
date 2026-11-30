#pragma once

#include "../IEditorAction.h"
#include "../../../core/interfaces/IProjectRepository.h"

#include <functional>

namespace Engine::Adapters::Editor::Actions
{

    class ExitAppAction : public IEditorAction
    {
    private:
        std::function<void()> on_exit_app_;

    public:
        ExitAppAction(std::shared_ptr<Core::Interfaces::ILogger> logger,
                      std::function<void()> on_exit_app)
            : IEditorAction(std::move(logger)), on_exit_app_(std::move(on_exit_app)) {}

        ~ExitAppAction() override = default;

        ExitAppAction(const ExitAppAction &) = delete;

        ExitAppAction &operator=(const ExitAppAction &) = delete;

        ExitAppAction(ExitAppAction &&other) noexcept : IEditorAction(std::move(other.logger_)),
                                                        on_exit_app_(std::move(other.on_exit_app_)) {}

        ExitAppAction &operator=(ExitAppAction &&other) noexcept
        {
            if (this != &other)
            {
                logger_ = std::move(other.logger_);
                on_exit_app_ = std::move(other.on_exit_app_);
            }
            return *this;
        }

        std::string getName() const override { return "Exit App"; }

        void execute(EditorState &) override
        {
            logger_->info("EXITING APP");
            if (on_exit_app_)
            {
                on_exit_app_();
            }
        }
    };
}