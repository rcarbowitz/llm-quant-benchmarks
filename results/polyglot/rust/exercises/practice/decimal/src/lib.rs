use num_bigint::BigInt;
use num_traits::{Zero, One};
use std::cmp::Ordering;
use std::ops::{Add, Sub, Mul};

/// Type implementing arbitrary-precision decimal arithmetic
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Decimal {
    /// The integer value that represents the decimal.
    /// The real value is `value / 10^scale`.
    value: BigInt,
    /// Number of decimal places (scale).
    scale: u32,
}

impl Decimal {
    /// Remove trailing zeros from the fractional part.
    fn normalize(&mut self) {
        while self.scale > 0 && (&self.value % 10).is_zero() {
            self.value /= 10;
            self.scale -= 1;
        }
    }

    /// Return a normalized clone of `self`.
    fn normalize_clone(&self) -> Decimal {
        let mut d = self.clone();
        d.normalize();
        d
    }

    /// Try to create a `Decimal` from a string slice.
    ///
    /// The string may contain an optional sign, an integer part,
    /// an optional fractional part separated by a dot, and may
    /// contain leading/trailing whitespace.
    ///
    /// Examples of accepted inputs:
    /// - `"123.45"`
    /// - `"-0.001"`
    /// - `"+42"`
    /// - `"0.0"`
    /// - `".5"`
    ///
    /// Returns `None` if the string is not a valid decimal.
    pub fn try_from(input: &str) -> Option<Decimal> {
        let s = input.trim();
        if s.is_empty() {
            return None;
        }

        let mut chars = s.chars();
        let mut sign = 1;
        let first = chars.next()?;
        let mut rest = String::new();

        match first {
            '-' => {
                sign = -1;
                rest.extend(chars);
            }
            '+' => {
                rest.extend(chars);
            }
            c if c.is_ascii_digit() || c == '.' => {
                rest.push(first);
                rest.extend(chars);
            }
            _ => return None,
        }

        let parts: Vec<&str> = rest.split('.').collect();
        if parts.len() > 2 {
            return None;
        }

        let int_part = parts[0];
        let frac_part = if parts.len() == 2 { parts[1] } else { "" };

        let int_value = if int_part.is_empty() {
            BigInt::zero()
        } else {
            match int_part.parse::<BigInt>() {
                Ok(v) => v,
                Err(_) => return None,
            }
        };

        let frac_value = if frac_part.is_empty() {
            BigInt::zero()
        } else {
            match frac_part.parse::<BigInt>() {
                Ok(v) => v,
                Err(_) => return None,
            }
        };

        let scale = frac_part.len() as u32;
        let ten_pow_scale = BigInt::from(10u32).pow(scale);
        let mut value = int_value * ten_pow_scale + frac_value;
        if sign == -1 {
            value = -value;
        }

        let mut dec = Decimal { value, scale };
        dec.normalize();
        Some(dec)
    }
}

impl PartialOrd for Decimal {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        let max_scale = std::cmp::max(self.scale, other.scale);
        let self_adj = &self.value * BigInt::from(10u32).pow((max_scale - self.scale) as u32);
        let other_adj = &other.value * BigInt::from(10u32).pow((max_scale - other.scale) as u32);
        self_adj.partial_cmp(&other_adj)
    }
}

impl Ord for Decimal {
    fn cmp(&self, other: &Self) -> Ordering {
        self.partial_cmp(other).unwrap()
    }
}

impl Add for Decimal {
    type Output = Decimal;
    fn add(self, rhs: Decimal) -> Decimal {
        let max_scale = std::cmp::max(self.scale, rhs.scale);
        let lhs_adj = &self.value * BigInt::from(10u32).pow((max_scale - self.scale) as u32);
        let rhs_adj = &rhs.value * BigInt::from(10u32).pow((max_scale - rhs.scale) as u32);
        let mut result = Decimal {
            value: lhs_adj + rhs_adj,
            scale: max_scale,
        };
        result.normalize();
        result
    }
}

impl Sub for Decimal {
    type Output = Decimal;
    fn sub(self, rhs: Decimal) -> Decimal {
        let max_scale = std::cmp::max(self.scale, rhs.scale);
        let lhs_adj = &self.value * BigInt::from(10u32).pow((max_scale - self.scale) as u32);
        let rhs_adj = &rhs.value * BigInt::from(10u32).pow((max_scale - rhs.scale) as u32);
        let mut result = Decimal {
            value: lhs_adj - rhs_adj,
            scale: max_scale,
        };
        result.normalize();
        result
    }
}

impl Mul for Decimal {
    type Output = Decimal;
    fn mul(self, rhs: Decimal) -> Decimal {
        let mut result = Decimal {
            value: self.value * rhs.value,
            scale: self.scale + rhs.scale,
        };
        result.normalize();
        result
    }
}
