#pragma once

#include "editor-state.h"

#include <utility>

namespace Engine::Adapters::Editor
{

	class IEditorAction
	{
	protected:
		std::shared_ptr<Core::Interfaces::ILogger> logger_;

	public:
		IEditorAction(std::shared_ptr<Core::Interfaces::ILogger> logger) : logger_(std::move(logger)) {}

		virtual ~IEditorAction() = default;

		IEditorAction(const IEditorAction &) = delete;

		IEditorAction &operator=(const IEditorAction &) = delete;

		IEditorAction(IEditorAction &&other) noexcept : logger_(std::move(other.logger_)) {}

		IEditorAction &operator=(IEditorAction &&other) noexcept
		{
			if (this != &other)
			{
				logger_ = std::move(other.logger_);
			}
			return *this;
		}

		virtual void execute(EditorState &state) = 0;
		virtual std::string getName() const = 0;
	};

}