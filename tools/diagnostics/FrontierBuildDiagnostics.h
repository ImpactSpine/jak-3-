#pragma once

// Temporary diagnostics for the Forgotten Frontier OpenGOAL level build.
// This header is copied into the user's separate jak-project checkout by
// tools/install_frontier_diagnostics.py. Remove it with that script's --remove
// option after the level builder is stable.

#include <exception>
#include <filesystem>
#include <fstream>
#include <mutex>
#include <string>
#include <system_error>
#include <utility>

namespace frontier_build_diagnostics {

inline void write_line(const std::string& message) noexcept {
  try {
    static std::mutex log_mutex;
    const std::lock_guard<std::mutex> lock(log_mutex);
    std::error_code ec;
    std::filesystem::create_directories("log", ec);
    std::ofstream output("log/frontier-diagnostics.log", std::ios::out | std::ios::app);
    if (!output) {
      return;
    }
    output << "[frontier-diag] " << message << '\n';
    output.flush();
  } catch (...) {
    // Diagnostics must never change the result of the build.
  }
}

inline void checkpoint(const std::string& message) noexcept {
  write_line("CHECKPOINT | " + message);
}

inline void exception(const char* location) noexcept {
  try {
    throw;
  } catch (const std::exception& error) {
    write_line(std::string("EXCEPTION | ") + location + " | " + error.what());
  } catch (...) {
    write_line(std::string("EXCEPTION | ") + location + " | non-standard exception");
  }
}

class Scope {
 public:
  explicit Scope(std::string name)
      : name_(std::move(name)), uncaught_on_entry_(std::uncaught_exceptions()) {
    write_line("BEGIN | " + name_);
  }

  ~Scope() {
    if (std::uncaught_exceptions() > uncaught_on_entry_) {
      write_line("UNWIND | " + name_);
    } else {
      write_line("END | " + name_);
    }
  }

  Scope(const Scope&) = delete;
  Scope& operator=(const Scope&) = delete;

 private:
  std::string name_;
  int uncaught_on_entry_;
};

}  // namespace frontier_build_diagnostics
