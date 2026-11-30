#include "state-manager.h"

namespace Engine::Adapters::Shared
{
	StateManager::StateManager(const std::shared_ptr<Core::Interfaces::ILogger> &logger,
							   std::unique_ptr<Core::Models::Project> project,
							   const std::shared_ptr<Core::Interfaces::IProjectRepository> &repo) : current_state_(AppState::Editor),
																							 logger_(logger),
																							 editor_state_(nullptr),
																							 game_engine_(nullptr),
																							 temporary_project_(std::move(project))
	{
		editor_menu_ = std::make_unique<Editor::MenuComponents>(logger_);
		editor_menu_->registerAction(std::make_unique<Editor::Actions::CreateUnitTypeAction>(logger_));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::CreateItemTypeAction>(logger_));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::ResizeMapAction>(logger_));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::PlaceUnitAction>(logger_));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::PlaceItemAction>(logger_));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::SaveProjectAction>(logger_, repo));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::LoadProjectAction>(
			logger_,
			repo,
			[this](std::unique_ptr<Core::Models::Project> new_project)
			{
				this->loadNewProject(std::move(new_project));
			}));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::RunSimulationAction>(
			logger_,
			[this]()
			{
				this->changeState(AppState::Runtime);
			}));
		editor_menu_->registerAction(std::make_unique<Editor::Actions::ExitAppAction>(
			logger_,
			[this]()
			{
				this->changeState(AppState::Exit);
			}));
		editor_state_ = std::make_unique<Editor::EditorState>(std::move(temporary_project_));
	}
	void StateManager::changeState(AppState new_state)
	{
		if (current_state_ == new_state)
			return;
		// Logic of exit of state
		if (current_state_ == AppState::Editor && editor_state_)
		{
			temporary_project_ = editor_state_->releaseProject();
			editor_state_ = nullptr;
		}
		else if (current_state_ == AppState::Runtime && game_engine_)
		{
			temporary_project_ = game_engine_->releaseProject();
			game_engine_ = nullptr;
		}
		// Logic of setting new state
		switch (new_state)
		{
		case AppState::Editor:
			editor_state_ = std::make_unique<Editor::EditorState>(std::move(temporary_project_));
			logger_->info("EDITOR IS RUNNING");
			current_state_ = AppState::Editor;
			break;
		case AppState::Runtime:
		{
			auto presenter = std::make_shared<RuntimeUI::GameTerminalPresenter>();
			game_engine_ = std::make_unique<Core::Runtime::GameEngine>(std::move(temporary_project_), logger_, presenter);
			game_engine_->start();
			logger_->info("ENGINE IS RUNNNING");
			current_state_ = AppState::Runtime;
			break;
		}
		case AppState::Exit:
			if (temporary_project_)
			{
				logger_->info("PROJECT '" + temporary_project_->getName() + "' SAFELY DEALLOCATED");
			}
		}
	}

	void StateManager::update()
	{
		switch (current_state_)
		{
		case AppState::Editor:
			if (editor_state_)
			{
				editor_menu_->update(*editor_state_);
			}
			break;
		case AppState::Runtime:
			if (game_engine_)
			{
				if (game_engine_->isActive())
				{
					game_engine_->update();
				}
				else
				{
					logger_->info("GAME SESSION FINISHED. RETURNING TO EDITOR WINDOW");
					changeState(AppState::Editor);
				}
			}
			break;
		case AppState::Exit:
			break;
		}
	}

	bool StateManager::isExiting() const
	{
		return current_state_ == AppState::Exit;
	}

	void StateManager::loadNewProject(std::unique_ptr<Core::Models::Project> new_project)
	{
		temporary_project_ = std::move(new_project);
		editor_state_ = std::make_unique<Editor::EditorState>(std::move(temporary_project_));
		current_state_ = AppState::Editor;
		logger_->info("EDITOR STATE SUCCESSFULLY RELOADED WITH LOADED PROJECT");
	}
}