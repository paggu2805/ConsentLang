"""Custom ConsentLang errors with source-line reporting."""


class ConsentLangError(Exception):
    """Base class for all ConsentLang errors."""

    error_type = "ConsentLang Error"

    def __init__(self, message: str, line: int | None = None):
        self.message = message
        self.line = line
        super().__init__(self.format())

    def format(self) -> str:
        if self.line is not None:
            return f"{self.error_type}\nLine {self.line}:\n{self.message}"
        return f"{self.error_type}\n{self.message}"


class ConsentLangSyntaxError(ConsentLangError):
    error_type = "ConsentLang Syntax Error"


class ValidationError(ConsentLangError):
    error_type = "ConsentLang Validation Error"


class UnknownDataError(ValidationError):
    error_type = "Unknown Data Error"

    def __init__(self, name: str, line: int | None = None):
        self.data_name = name
        super().__init__(f"Undeclared data category: {name}", line)


class UnknownPurposeError(ValidationError):
    error_type = "Unknown Purpose Error"

    def __init__(self, name: str, line: int | None = None):
        self.purpose_name = name
        super().__init__(f"Undeclared purpose: {name}", line)


class DateValidationError(ValidationError):
    error_type = "DateValidationError"


class ExpirationError(ValidationError):
    error_type = "ExpirationError"


class DuplicateDeclarationError(ValidationError):
    error_type = "DuplicateDeclarationError"


class PolicyConflictError(ValidationError):
    error_type = "POLICY CONFLICT DETECTED"

    def __init__(self, data: str, purpose: str, when, line: int | None = None,
                 other_line: int | None = None):
        self.data = data
        self.purpose = purpose
        self.when = when
        self.other_line = other_line
        super().__init__(
            f"Data: {data}\nPurpose: {purpose}\nDate: {when}\n\n"
            "Two contradictory actions have been defined for the same date and scope.\n"
            "Please resolve the conflict.",
            line,
        )


class LanguageRuntimeError(ConsentLangError):
    error_type = "ConsentLang Runtime Error"
