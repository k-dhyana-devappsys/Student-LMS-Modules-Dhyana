"""Shared enumerations used across modules."""

from enum import StrEnum


class Environment(StrEnum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class UserRole(StrEnum):
    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    INSTRUCTOR = "instructor"
    LEARNER = "learner"


class ContentType(StrEnum):
    VIDEO = "video"
    PDF = "pdf"
    SCORM = "scorm"
    H5P = "h5p"
    TEXT = "text"
    CODE = "code"
    INTERACTIVE = "interactive"


class AssessmentType(StrEnum):
    QUIZ = "quiz"
    CODING = "coding"
    ESSAY = "essay"
    ASSIGNMENT = "assignment"
    LAB = "lab"


class LabSandboxMode(StrEnum):
    REMOTE = "remote"
    LOCAL = "local"


class LabTechnology(StrEnum):
    JAVA = "java"
    DOTNET = "dotnet"
    PYTHON = "python"
    NODEJS = "nodejs"
    KUBERNETES = "kubernetes"
    DOCKER = "docker"
    SPRING_BOOT = "spring_boot"
    REACT = "react"


class EnrollmentStatus(StrEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    DROPPED = "dropped"
    WAITLISTED = "waitlisted"
    EXPIRED = "expired"


class NotificationType(StrEnum):
    EMAIL = "email"
    PUSH = "push"
    IN_APP = "in_app"
    SMS = "sms"


class ProctoringMode(StrEnum):
    NONE = "none"
    BASIC = "basic"
    KIOSK = "kiosk"
    FULL = "full"
