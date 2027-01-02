#pragma once

#include "fx/fwd.hpp"

/** The fixture library. */
namespace fx {

/** A widget with a size. */
class Widget {
 public:
  /** The size in pixels. */
  [[nodiscard]] int size() const { return 1; }
};

}  // namespace fx
